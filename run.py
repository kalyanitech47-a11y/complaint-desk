from desk.loader import load_complaints

complaints, refused = load_complaints("data/complaints.csv")
print(f"Loaded {len(complaints)} complaints , refused {len(refused)}")

for r in refused:
    print(" ", r["row"], "-", r["reason"])