import os
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
import google.generativeai as genai
from PIL import Image
import io

app = FastAPI()

genai.configure(api_key=os.environ["GEMINI_API_KEY"])

SUBJECT_PROMPTS = {
    "math": "Реши математический пример или задачу на этом фото. Дай только ответ с кратким пояснением.",
    "russian": "Проверь задание по русскому языку, исправь ошибки, дай правильный ответ. Объясни правило.",
    "physics": "Реши задачу по физике, покажи решение и ответ.",
    "chemistry": "Определи вещества или реши задачу по химии, дай ответ.",
    "other": "Помоги с заданием на фото: дай правильный ответ и объяснение."
}

async def process_image(file: UploadFile, subject: str):
    image_data = await file.read()
    image = Image.open(io.BytesIO(image_data))
    # Используем актуальную модель
    model = genai.GenerativeModel("gemini-1.5-flash-latest")
    prompt = SUBJECT_PROMPTS.get(subject, SUBJECT_PROMPTS["other"])
    response = model.generate_content([prompt, image])
    return response.text

@app.post("/check-task")
async def check_task(file: UploadFile = File(...), subject: str = Form("other")):
    try:
        answer = await process_image(file, subject)
        return JSONResponse(content={"answer": answer, "error": None})
    except Exception as e:
        return JSONResponse(content={"answer": None, "error": str(e)})

@app.post("/check-math")
async def check_math(file: UploadFile = File(...), subject: str = Form("math")):
    try:
        answer = await process_image(file, subject)
        return JSONResponse(content={"answer": answer, "error": None})
    except Exception as e:
        return JSONResponse(content={"answer": None, "error": str(e)})
