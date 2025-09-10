
import azure.functions as func
import datetime
import json
import logging
from app import app

app = func.AsgiFunctionApp(app=app)