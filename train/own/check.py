"""Validation loss and fragility of weight folders, on the validation set `own.train` uses.

    PYTHONPATH=. <Faynt venv>/python -m own.check FOLDER... [--delays 0,12] [--character YOSHI --val-sixth 1]

--delays is the list the model was trained with (its name codes depend on it); Faynt's released models take no code
and are read at no delay. Prints, per folder, the loss at each delay and `own.train.health`.
"""
import argparse

from transformers import AutoModel

from . import data
from .train import health, validate

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folders", nargs="+")
    ap.add_argument("--delays", default="0,1,2,3,4")
    ap.add_argument("--val-sixth", type=int, default=6)
    ap.add_argument("--character", help="only this character's sides (e.g. YOSHI)")
    a = ap.parse_args()
    character = None
    if a.character:
        import melee

        character = melee.Character[a.character].value
    held = data.held_out(a.val_sixth, character)
    for folder in a.folders:
        model = AutoModel.from_pretrained(folder, trust_remote_code=True).cuda()
        named = model.config.model_config["condition_on_player_name"]
        delays = [int(x) for x in a.delays.split(",")] if named else [0]
        print(folder, validate(model, held, delays), health(model, data.at_delay(held, slice(0, 64), delays, delays[0])),
              flush=True)
