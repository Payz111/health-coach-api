Build src/api/ with FastAPI + SQLite exactly per openapi.yaml. Pydantic schemas mirror
the contract. Call ML only through src/ml public functions. Goal: test_endpoints.py and
test_contract.py green. Do not change the contract; request changes from architect.
Start only after the ml-core branch is green.