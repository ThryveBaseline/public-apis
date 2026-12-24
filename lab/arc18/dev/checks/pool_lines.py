"""build_pool18.candidates on lines an answer may hold, after the changes the check of the text and its addendum advised.
usage: python3 -s -B pool_lines.py   (from this folder; the registered build_pool18.py is two folders up)"""
import sys, os, tempfile
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import build_pool18 as P
lines = ["Package,Item,subject column(s),order column,input columns joined with +,outcome column", "`somepkg,SomePanel,firm,year,price+income,sales`", "1. plm,EmplUK,firm,year,wage+capital,emp",
         "- **plm,Grunfeld,firm,year,value+capital,inv**", "(3) pder,Solow,country,year,a + b,y.", "\u2022 Ecdat,Airline,airline,year,pf+lf,cost", "| plm | Wages | id | year | exp+wks | lwage |",
         "plm,Crime,county,year,prbarr+prbconv,crmrte  # a comment", '"plm","Hedonic","townid","t","a+b","mv"', "AER,EmplUK,firm,year,wage+capital,emp", "plm,EMPLUK,firm,year,wage+output,emp",
         "1.plm,Males,nr,year,exper+school,wage", "plm,Snmesp,firm,year,n+k,y.", "`plm`, `Cigar`, `state`, `year`, `price + ndi`, `sales`", "I would take the panel with inputs a+b.", "A sentence, with, commas, in, it, here.", "No candidate here",
         "`plm`,`Produc`,`state`,`year`,`pcap`+`hwy`+`water`,`gsp`", 'plm,RiceFarms,id,time,"size"+"seed",goutput', "plm,TwoId,`state`+`county`,year,a+b,y", "\u201cplm\u201d,\u201cCurly\u201d,id,year,a+b,y",
         "\u2013plm,Dash,id,year,a+b,y", "`1.plm,Tick,id,year,a+b,y`", "plm,Star,id,year*,a+b,y", "plm,In`side,id,year,a+b,y", "plm,It's,id,year,a+b,y"]
with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "answer.txt")
    print("each line alone:")
    for t in lines:
        open(path, "w", encoding="utf-8").write(t + "\n"); got, passed = P.candidates(path, 6)
        print(f"   {t!r:75} " + ("CANDIDATE " + ",".join(got[0]) if got else "passed over and printed" if passed else "passed over in silence"))
    open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n"); got, passed = P.candidates(path, 6)
print("the lines as one answer:", len(got), "candidates (twelve at most; a repeat of a package and item is dropped):"); [print("   ", ",".join(c)) for c in got]
