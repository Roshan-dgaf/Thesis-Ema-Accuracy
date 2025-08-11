from typing import Union
import os

from fastapi import FastAPI
import pandas as pd

from create_html import create_response
from manager import StrategyManager
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

app = FastAPI()

origins = [
    "http://localhost.tiangolo.com",
    "https://localhost.tiangolo.com",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:8080",
    "http://127.0.0.1:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/run_strategy")
def run_strategy(strategy: str = "",  from_date: str = "", to_date: str = "",isDay: bool = True):
    try:
        strategy_manager = StrategyManager(args={'strategy': strategy, 'isDay': isDay, 'start_date':from_date, 'end_date': to_date})
        result = strategy_manager.run_startegy()
        data = create_response(strategy=strategy, start_date=from_date, end_date=to_date, isDay=isDay)
        return data
    except Exception as e:
        import traceback
        print(f"Error in run_strategy: {str(e)}")
        print(f"Traceback: {traceback.format_exc()}")
        return JSONResponse(
            content={"error": f"Strategy execution failed: {str(e)}"}, 
            status_code=500
        )

@app.get("/single_stock")
def get_single_stock(symbol: str = "", strategy: str = ""):
    try:
        # Try to find the file with strategy suffix first
        if strategy:
            file_path = f"result/{symbol}_{strategy}.xlsx"
        else:
            # Try common strategy names if no strategy specified
            strategies = ["tenandtwentysma", "threeandsixema", "rsiandmac", "atrandmaccrossover", "rsioversoldbounce", "breakoutwithvolumeandrsi", "volumediscrepancy"]
            file_path = None
            for s in strategies:
                test_path = f"result/{symbol}_{s}.xlsx"
                if os.path.exists(test_path):
                    file_path = test_path
                    break
            
            if not file_path:
                # Fallback to original naming
                file_path = f"result/{symbol}.xlsx"
        
        df = pd.read_excel(file_path, sheet_name='Sheet1')
        data_json = df.to_json(orient="records")
        return data_json
    except Exception as e:
        return JSONResponse(content={"error": f"File not found for symbol {symbol}"}, status_code=404)



@app.get("/items/{item_id}")
def read_item(item_id: int, q: Union[str, None] = None):
    return {"item_id": item_id, "q": q}