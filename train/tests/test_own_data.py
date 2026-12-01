"""own.data: windows are aligned to the delay, and records survive the trip to tensors."""
import random

import numpy as np
import torch
from own import data, hal


def _frames(n):
    f = np.zeros(n, hal.FRAME)
    f["pad"]["buttons"] = np.arange(n) % 251
    f["p0"]["x"] = np.arange(n)
    f["p0"]["facing"] = np.arange(n) % 2 == 0
    f["item_type"][:, 3] = np.arange(n) % 7
    return f


def test_window_alignment():
    f = _frames(2000)
    labels = dict(character=14, opponent=1, stage=25, rank=3, won=True)
    seen = set()
    for w in data.windows(f, labels, (0, 12), random.Random(0)):
        d = (0, 12)[w["meta"][5]]
        assert w["meta"][4] == data.code((0, 12), d, 3, True) == w["meta"][5] + 2 * 7
        seen.add(d)
        s = int(w["frames"]["p0"]["x"][0])
        assert len(w["frames"]) == data.WINDOW and w["meta"][3] == hal.FIRST_FRAME + s
        assert (w["pad"]["buttons"] == f["pad"]["buttons"][s + d:s + d + data.WINDOW]).all()
        assert (w["target"]["buttons"] == f["pad"]["buttons"][s + d + 1:s + d + 1 + data.WINDOW]).all()
    assert seen == {0, 12}


def test_tensors_round_trip():
    f = _frames(2000)
    labels = dict(character=14, opponent=1, stage=25, rank=3, won=True)
    ws = list(data.windows(f, labels, (0,), random.Random(1)))[:3]
    game, pad, target, name, valid = data.tensors(data.collate(ws), device="cpu")
    for i, w in enumerate(ws):
        assert torch.equal(game["p0"]["x"][i], torch.from_numpy(w["frames"]["p0"]["x"].copy()))
        assert torch.equal(game["p0"]["facing"][i], torch.from_numpy(w["frames"]["p0"]["facing"].copy()))
        assert torch.equal(game["items"]["type"][i, :, 3], torch.from_numpy(w["frames"]["item_type"][:, 3].astype(np.int64)))
        assert torch.equal(pad["buttons"]["A"][i], torch.from_numpy((w["pad"]["buttons"] & 1).astype(bool)))
    assert game["items"]["exists"].shape == (3, data.WINDOW, 15) and game["p0"]["character"][0, 0] == 14
    assert name.shape == valid.shape == (3, data.WINDOW)


def test_games_mix_shards():
    w = data.Windows.__new__(data.Windows)
    w.shard = lambda path, opted_out: iter([(path, i) for i in range(5)])
    files = [(n, False) for n in "abcdef"]
    plain = list(w.games(files))
    mixed = list(w.games(files, 3, random.Random(0)))
    assert plain == [(n, i) for n in "abcdef" for i in range(5)]
    assert sorted(mixed) == sorted(plain) and len({n for n, _ in mixed[:6]}) > 1
    for n in "abcdef":  # each shard's games stay in order
        assert [i for m, i in mixed if m == n] == list(range(5))


def test_character_filter(monkeypatch):
    rows = [dict(p1_character=17, p2_character=1), dict(p1_character=2, p2_character=1)]
    monkeypatch.setattr(data, "read_shard", lambda path, columns: iter(rows))
    monkeypatch.setattr(hal, "game", lambda row: [(None, dict(character=row[f"p{i}_character"], rank=4)) for i in (1, 2)])
    w = data.Windows.__new__(data.Windows)
    w.character = 17
    assert [l["character"] for _, l in w.shard("x", False)] == [17]
    assert list(w.shard("x", True)) == []  # an opted-out folder's own player is never imitated
    w.character = None
    assert len(list(w.shard("x", False))) == 4


def test_held_out_window_at_each_delay():
    f = _frames(data.WINDOW + data.MARGIN + 1)
    held = dict(frames=np.stack([f, f]), labels=np.array([[14, 1, 25, -100, 3, 1], [1, 14, 25, -100, 4, 0]], np.int32))
    delays = (0, 1, 2, 3, 4)
    for d in delays:
        b = data.at_delay(held, slice(0, 2), delays, d)
        assert b["meta"][:, 4].tolist() == [data.code(delays, d, 3, True), data.code(delays, d, 4, False)]
        assert b["meta"][:, 5].tolist() == [d, d] and max(b["meta"][:, 4]) < data.CODES
        game, pad, target, name, valid = data.tensors(b, device="cpu")
        assert torch.equal(game["p0"]["x"][0], torch.arange(data.WINDOW).float())
        bits = lambda t: sum(t["buttons"][n][0].long() << i for i, n in enumerate(("A", "B", "X", "Y", "Z", "L", "R", "D_UP")))
        assert torch.equal(bits(pad), torch.from_numpy(f["pad"]["buttons"][d:d + data.WINDOW].astype(np.int64)))
        assert torch.equal(bits(target), torch.from_numpy(f["pad"]["buttons"][d + 1:d + 1 + data.WINDOW].astype(np.int64)))


def test_optimizer_split_is_faynts():
    """Faynt's released checkpoint.pt: Muon holds 35 matrices with 6,389,760 weights; AdamW decays all the rest."""
    from own.train import build, optimizers

    model = build()
    muon, adamw = optimizers(model)
    held = [p for g in muon.param_groups for p in g["params"]]
    assert len(held) == 35 and sum(p.numel() for p in held) == 6389760
    rest = [p for g in adamw.param_groups for p in g["params"]]
    assert len(held) + len(rest) == len(list(model.parameters())) and adamw.param_groups[0]["weight_decay"] > 0
