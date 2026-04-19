from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3

app = FastAPI()

class Prompt(BaseModel):
    title: str
    content: str
    category: str

conn = sqlite3.connect("prompts.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS prompts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        content TEXT,
        category TEXT
    )
""")
conn.commit()

@app.post("/prompts")
def create_prompt(new_prompt: Prompt):
    cursor.execute("INSERT INTO prompts (title, content, category) VALUES (?, ?, ?)",
                   (new_prompt.title, new_prompt.content, new_prompt.category))
    conn.commit()

    return {"message": "Prompt saved successfully!",
            "data": new_prompt}

@app.get("/prompts")
def get_all_prompts():
    cursor.execute("SELECT * FROM prompts")
    rows = cursor.fetchall()

    formatted_prompts = []
    for row in rows:
        formatted_prompts.append({
            "id": row[0],
            "title": row[1],
            "content": row[2],
            "category": row[3]
        })

    return {"total_prompts": len(formatted_prompts),
            "prompts": formatted_prompts}

@app.put("/prompts/{prompt_id}")
def update_prompt(prompt_id: int, updated_prompt: Prompt):
    cursor.execute("UPDATE prompts SET title = ?, content = ?, category = ? WHERE id = ?",
                   (updated_prompt.title, updated_prompt.content, updated_prompt.category, prompt_id))
    conn.commit()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Prompt not found!")

    return {"message": f"Prompt {prompt_id} updated successfully!",
            "data": updated_prompt}

@app.delete("/prompts/{prompt_id}")
def delete_prompt(prompt_id: int):
    cursor.execute("DELETE FROM prompts WHERE id = ?",
                   (prompt_id,))
    conn.commit()

    return {"message": f"Prompt {prompt_id} deleted!"}