from fastapi import FastAPI, UploadFile, Path, Form, HTTPException
import os
from .utils.file import save_to_disk
from .config import UPLOAD_DIR
from .db.collections.files import files_collection, FileSchema
from .queue.q import q
from .queue.workers import process_file
from bson import ObjectId
from bson.errors import InvalidId

app = FastAPI()


@app.get("/")
def hello():
    return {"status": "healthy"}


@app.get("/{id}")
async def get_file_by_id(id: str = Path(..., description="ID of the file")):
    try:
        object_id = ObjectId(id)
    except InvalidId:
        raise HTTPException(status_code=404, detail="File not found")

    db_file = await files_collection.find_one({"_id": object_id})

    if db_file is None:
        raise HTTPException(status_code=404, detail="File not found")

    return {
        "_id": str(db_file["_id"]),
        "name": db_file["name"],
        "status": db_file["status"],
        "result": db_file["result"] if "result" in db_file else None,
    }


@app.post("/upload")
async def upload_file(
    file: UploadFile,
    question: str = Form(..., description="User's question")
):
    db_file = await files_collection.insert_one(
        document=FileSchema(
            name=file.filename,
            status="saving"
        )
    )

    safe_name = os.path.basename(file.filename or "upload.pdf")
    file_path = os.path.join(UPLOAD_DIR, str(db_file.inserted_id), safe_name)

    await save_to_disk(file=await file.read(), path=file_path)

    q.enqueue(process_file, str(db_file.inserted_id), file_path, question)

    # MongoDB Save
    await files_collection.update_one({"_id": db_file.inserted_id}, {
        "$set": {
            "status": "queued"
        }
    })

    return {"file_id": str(db_file.inserted_id)}
