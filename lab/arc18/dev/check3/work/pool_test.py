"""build_pool18.candidates on lines an answer may hold. usage: pool_test.py <audit folder>"""
import sys, os
sys.dont_write_bytecode = True
B = sys.argv[1]; sys.path.insert(0, os.path.join(B, "work", "arc18"))
import build_pool18 as P
lines = ["Package,Item,subject column(s),order column,input columns joined with +,outcome column", "`somepkg,SomePanel,firm,year,price+income,sales`", "1. plm,EmplUK,firm,year,wage+capital,emp", "- **AER,Fatalities,state,year,beertax+income,fatal**",
         "(3) pder,Solow,country,year,a + b,y.", "\u2022 Ecdat,Airline,airline,year,pf+lf,cost", "| plm | Wages | id | year | exp+wks | lwage |", "plm,Crime,county,year,prbarr+prbconv,crmrte  # a comment", "\"plm\",\"Hedonic\",\"townid\",\"t\",\"a+b\",\"mv\"",
         "AER,EmplUK,firm,year,wage+capital,emp", "plm,EMPLUK,firm,year,wage+output,emp", "1.plm,Males,nr,year,exper+school,wage", "plm,Snmesp,firm,year,n+k,y."]
path = os.path.join(B, "work", "out", "answer_test.txt"); open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
got, passed = P.candidates(path, 6)
print("candidates:"); [print("   ", ",".join(c)) for c in got]
print("passed over and printed:"); [print("   ", t) for t in passed]
print("passed over in silence:"); [print("   ", t) for t in lines if t.strip() not in passed and not any(c[1] in t for c in got)]
