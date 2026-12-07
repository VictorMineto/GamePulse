import argparse
import json
from pathlib import Path
import pandas as pd
from .ingest import collect, demo, GAMES
from .warehouse import validate, build
from .report import report
from .experiments import event_study

def main():
    parser = argparse.ArgumentParser(description="GamePulse review analytics")
    sub = parser.add_subparsers(dest="command",required=True)
    for name in ["demo","collect"]:
        p = sub.add_parser(name)
        p.add_argument("--out",type=Path,default=Path(f"data/{name}.csv"))
        if name=="collect":
            p.add_argument("--pages",type=int,default=20)
            p.add_argument("--apps",type=int,nargs="+",default=list(GAMES))
    p = sub.add_parser("archive")
    p.add_argument("--csv",type=Path,default=Path("data/archive_raw.csv"))
    p.add_argument("--out",type=Path,default=Path("data/archive.csv"))
    p.add_argument("--provenance",type=Path,default=Path("data/provenance.json"))
    p = sub.add_parser("analyze")
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--database",type=Path,default=Path("data/gamepulse.duckdb"))
    p.add_argument("--output",type=Path,default=Path("reports"))
    p = sub.add_parser("event")
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--game",required=True)
    p.add_argument("--date",required=True)
    p.add_argument("--window",type=int,default=14)
    args = parser.parse_args()
    if args.command == "archive":
        from .archive import download, import_archive, provenance
        path = args.csv if args.csv.is_file() else download(args.csv)
        frame = validate(import_archive(path))
        args.out.parent.mkdir(parents=True,exist_ok=True)
        frame.to_csv(args.out,index=False)
        args.provenance.parent.mkdir(parents=True,exist_ok=True)
        args.provenance.write_text(json.dumps(provenance(path,frame),indent=2),encoding="utf-8")
        print(f"Imported {len(frame)} archived Steam reviews")
        return
    if args.command in ("demo","collect"):
        frame = demo() if args.command=="demo" else pd.concat([collect(app,args.pages) for app in args.apps],ignore_index=True)
        frame = validate(frame)
        args.out.parent.mkdir(parents=True,exist_ok=True)
        frame.to_csv(args.out,index=False)
        print(f"Saved {len(frame)} {frame.source.iloc[0]} reviews to {args.out}")
    else:
        frame = validate(pd.read_csv(args.input,dtype={"review_id":str}))
        if args.command=="event":
            if args.window<1:
                parser.error("--window must be positive")
            result = event_study(frame,args.game,args.date,args.window)
        else:
            args.database.parent.mkdir(parents=True,exist_ok=True)
            build(frame,args.database)
            result = report(frame,args.database,args.output)
        print(json.dumps(result,indent=2))

if __name__=="__main__":
    main()
