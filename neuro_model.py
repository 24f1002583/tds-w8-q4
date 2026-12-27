# Instance: FG-2ACEC8B11D
# Solver: OR-Tools CP-SAT  (pip install ortools)
from ortools.sat.python import cp_model

JOBS = ["J1","J2","J3","J4","J5","J6","J7","J8","J9",
        "J10","J11","J12","J13","J14","J15","J16","J17","J18"]
LINES = ["M1","M2","M3","M4","M5","M6"]   # line number = priority tier

# Costs for M1..M6
COST = {
 "J1":[3,13,11,7,13,13],  "J2":[10,3,8,10,10,11],  "J3":[9,12,1,9,13,12],
 "J4":[10,10,12,8,8,1],   "J5":[3,13,9,11,10,13],  "J6":[9,10,12,1,13,13],
 "J7":[10,2,13,10,9,9],   "J8":[13,12,2,11,13,1],  "J9":[12,13,8,11,9,1],
 "J10":[10,2,13,8,13,13], "J11":[12,7,9,10,3,7],   "J12":[13,7,8,10,3,10],
 "J13":[7,13,7,2,7,12],   "J14":[8,7,8,7,11,1],    "J15":[12,7,7,2,12,8],
 "J16":[12,13,11,10,10,1],"J17":[11,12,3,9,10,13], "J18":[1,13,9,7,11,11],
}

# Section B, with the Section G waiver (J16 may use M6)
CLEARED = {
 "J1":["M1","M3","M4","M5"],  "J2":["M1","M2","M3"],       "J3":["M1","M2","M3"],
 "J4":["M3","M4","M5","M6"],  "J5":["M1","M4","M5","M6"],  "J6":["M4","M5"],
 "J7":["M2","M4","M5"],       "J8":["M3","M4","M6"],       "J9":["M1","M2","M4","M6"],
 "J10":["M2","M3"],           "J11":["M1","M2","M3","M5"], "J12":["M1","M3","M5","M6"],
 "J13":["M1","M3","M4"],      "J14":["M1","M6"],           "J15":["M3","M4"],
 "J16":["M1","M2","M3","M6"], "J17":["M2","M3","M5"],      "J18":["M1","M2"],
}

m = cp_model.CpModel()
x = {(j,l): m.NewBoolVar(f"{j}_{l}") for j in JOBS for l in LINES}

for j in JOBS:
    m.AddExactlyOne(x[j,l] for l in LINES)
    for l in LINES:
        if l not in CLEARED[j]:
            m.Add(x[j,l] == 0)

for l in LINES:                                   # Section A
    m.Add(sum(x[j,l] for j in JOBS) <= 4)
m.Add(sum(x[j,"M1"] for j in JOBS) == 3)          # Section E2

for a,b in [("J1","J4"),("J12","J3"),("J16","J6"),("J6","J7"),("J10","J9")]:  # C
    for l in LINES:
        m.Add(x[a,l] + x[b,l] <= 1)

def tier(j):
    return sum((i+1)*x[j,l] for i,l in enumerate(LINES))

for a,b in [("J10","J12"),("J10","J4"),("J2","J11"),("J7","J15")]:            # D
    m.Add(tier(a) < tier(b))

m.Minimize(sum(COST[j][i]*x[j,l] for j in JOBS for i,l in enumerate(LINES)))

s = cp_model.CpSolver()
status = s.Solve(m)
print(s.StatusName(status), s.ObjectiveValue())
print({j: l for j in JOBS for l in LINES if s.Value(x[j,l])})