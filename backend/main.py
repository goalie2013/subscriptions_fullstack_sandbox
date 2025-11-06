from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from pydantic import ValidationError
from typing import Annotated
from models import Item, ItemCreate
import boto3
import os
import json
from uuid import UUID, uuid4

from dotenv import load_dotenv

load_dotenv()

AWS_BUCKET_NAME = os.getenv("AWS_BUCKET_NAME")
S3_REGION = os.getenv("S3_REGION")
ENV = os.getenv("ENV")

print('ENV: ', ENV)

s3 = boto3.client("s3")

app = FastAPI()

@app.get("/")
def root():
    return {"message" : "Hello World!"}


@app.post("/items/", response_model=Item)
async def create_item(
    item_form: Annotated[str, Form(...)],
    logo_file: UploadFile = File(...)
):
    try:
        item_data = ItemCreate(**json.loads(item_form))
    except ValidationError:
        raise HTTPException(status_code=422, detail="Bad item JSON")

    # Generate unique filename
    ext = os.path.splitext(logo_file.filename)[1]
    logo_file_name = f"{uuid4()}{ext}"

    if os.getenv("ENV") == "prod":
        # Upload to S3
        s3.upload_fileobj(
            logo_file.file,
            AWS_BUCKET_NAME,
            logo_file_name,
            ExtraArgs={"ContentType": logo_file.content_type}
        )
        logo_url = f"https://{AWS_BUCKET_NAME}.s3.{S3_REGION}.amazonaws.com/{logo_file_name}"

    else:
        # Save locally for dev
        os.makedirs("static/logos", exist_ok=True)
        file_location = f"static/logos/{logo_file_name}"
        with open(file_location, "wb") as f:
            f.write(await logo_file.read())
        logo_url = f"/static/logos/{logo_file_name}"
    

    item = Item(name=item_data.name, 
                description=item_data.description, 
                price=item_data.price, 
                renewalDate=item_data.renewalDate,
                logo_url=logo_url)

    return item # will return as application/json