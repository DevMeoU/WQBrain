from simulator import WQSession
from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.responses import JSONResponse
from schemas import Alpha
from math import ceil
import os
from pydantic import ValidationError

credfiles = []

for file in os.listdir("creds"):
    if file.endswith(".json"):
        credfiles.append(f"creds/{file}")


sessions = [
    WQSession(json_fn=file) for file in credfiles if not file.endswith("example.json")
]


def chunk_into_n(lst, n):
    size = ceil(len(lst) / n)
    return list(map(lambda x: lst[x * size : x * size + size], list(range(n))))


def simulate_all(data: list[Alpha]):
    global sessions

    data_chunks = chunk_into_n(data, len(sessions))

    # Assign each chunk of data to a WQSession
    for i, session in enumerate(sessions):
        print(f"Simulating for session {i}...")
        chunk = [dict(data_chunks[i][k]) for k in range(len(data_chunks[i]))]
        print(chunk)
        session.simulate(chunk)


app = FastAPI()


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.post("/add_alphas")
def add_simulate(alphas: list[Alpha], bgt: BackgroundTasks):
    try:
        # Validate each alpha individually to provide better error messages
        validated_alphas = []
        for i, alpha_data in enumerate(alphas):
            try:
                if isinstance(alpha_data, dict):
                    validated_alpha = Alpha(**alpha_data)
                else:
                    validated_alpha = alpha_data
                validated_alphas.append(validated_alpha)
            except ValidationError as ve:
                print(f"Validation error for alpha {i}: {ve}")
                print(f"Alpha data: {alpha_data}")
                raise HTTPException(status_code=422, detail=f"Validation error for alpha {i}: {ve.errors()}")
        
        bgt.add_task(simulate_all, validated_alphas)
        return {"status": "Added to queue!", "count": len(validated_alphas)}
    except Exception as e:
        print(f"Error in add_alphas: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
