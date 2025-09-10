import azure.functions as func
import datetime
import json
import logging
from fastapi import FastAPI
from routes.user import router as user_router
from routes.role import router as role_router




app = FastAPI()

app.include_router(user_router, prefix="/api")
app.include_router(role_router, prefix="/api")

func_app = func.AsgiFunctionApp(app=app, http_auth_level=func.AuthLevel.ANONYMOUS)