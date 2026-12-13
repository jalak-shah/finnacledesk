# Module 3a: Requirement Verification Questions

## Q1 — What does "newest first" mean in the data?

The CSV has two date columns: `expense_date` (when the expense happened) and `submitted_on`
(when the claim was filed). Which one defines "newest first"?

- A. `submitted_on` — the date the employee filed the claim. ← **My recommendation**: this is
  when the desk received the claim, so it matches what an employee would expect to see at the top.
- B. `expense_date` — the date of the actual expense.
- C. Either column; they are always the same in this data.
- D. Other (please describe).

[Answer]: B

## Q2 — What field format for `amount`?

The task says "amounts in rupees". The CSV stores plain numbers like `4200`. What should the
tool return in JSON?

- A. A plain number, e.g. `4200` (integer). ← **My recommendation**: simplest and easiest for
  the model to read; the description can say the unit is rupees.
- B. A string with the symbol, e.g. `"₹4200"`.
- C. A float, e.g. `4200.0`.
- D. Other (please describe).

[Answer]: A

## Q3 — What to return when the employee has no claims?

Employee E999 is unknown, and a known employee might simply have filed no claims yet. Should
the tool return an empty list `[]`, or raise an error?

- A. Return `[]`. ← **My recommendation**: an empty list is correct data ("no claims yet"),
  whereas an error implies something went wrong.
- B. Raise an error.
- C. Return a JSON object with a message field.
- D. Other (please describe).

[Answer]: A

## Assumptions I am making

1. **Sort column is `submitted_on`** (pending your answer to Q1). The test data for E012 has
   EXP-0031 submitted 2026-12-02 and EXP-0027 submitted 2026-11-21, and the locked test
   expects `["EXP-0031", "EXP-0027"]` — newest first. This confirms `submitted_on`.

2. **`decided_by` is not in the tool's output.** The locked test checks for exactly these eight
   fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`,
   `submitted_on`. `decided_by` is in the CSV but not in the test, so I will omit it.

3. **Only `finnacle_mcp_server/server.py` changes.** No other application file needs touching.

4. **`mcp==1.30.0` stays.** I will not alter `pyproject.toml`.
