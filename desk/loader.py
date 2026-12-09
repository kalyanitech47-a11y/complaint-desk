import pandas as pd
from pydantic import ValidationError

from desk.models import Complaint

def load_complaints(path):
    df = pd.read_csv(path, dtype=str).fillna("")
    good, refused = [],[]
    for row in df.to_dict(orient="records"):
        try:
            good.append(Complaint(
                complaint_id=row["ComplaintID"],
                customer_id=row["CustomerID"],
                channel=row["Channel"],
                text=row["Complaint"],
            ))
        except ValidationError as err:
            first = err.errors()[0]
            reason = f"{first['loc'][0]}: {first['msg']}"
            refused.append({"row": row["ComplaintID"], "reason": reason})
    return good, refused