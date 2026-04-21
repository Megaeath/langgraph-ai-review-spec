# LangChain vs LangGraph Comparison Demo

โปรเจกต์นี้สาธิตความแตกต่างระหว่างการใช้ **LangChain (แบบดั้งเดิม/LCEL)** และ **LangGraph** ในการสร้างระบบ AI ที่มีการวนซ้ำ (Loop) และการทำงานร่วมกันระหว่าง Agent (Multi-Agent)

## 🛠️ การเตรียมตัว (Setup)

1. **ติดตั้ง Library ที่จำเป็น**:

    ```bash
    pip install -r requirements.txt
    ```

2. **ตั้งค่า Google AI API Key**:
    คุณต้องมี API Key จาก Google AI Studio เพื่อให้โค้ดทำงานได้จริง:

    ```bash
    export GOOGLE_API_KEY='your-api-key-here'
    ```

    *(หรือแก้ไขในไฟล์ `.py` ตรงบรรทัด `os.environ["GOOGLE_API_KEY"]`)*

---

## 📂 รายละเอียด Use Cases

### Use Case 1: ระบบเขียนบทความและคุมความยาว (Single Agent Loop)

เป็นการทดสอบ AI ตัวเดียวที่เขียนบทความ หากยาวเกินไปให้กลับไปเขียนใหม่จนกว่าจะสั้นลง

* **LangChain**: รันไฟล์ `langchain_demo.py`
  * *สิ่งที่ควรสังเกต*: ใช้ Python `while loop` ควบคุมการทำงานข้างนอก Chain
* **LangGraph**: รันไฟล์ `langgraph_demo.py`
  * *สิ่งที่ควรสังเกต*: ใช้ `Conditional Edge` ใน Graph เพื่อวนกลับไปหา Node เดิม

**วิธีรัน**:

```bash
python langchain_demo.py
python langgraph_demo.py
```

---

### Use Case 2: ทีม Coder และ Reviewer (Multi-Agent Handoff)

เป็นการทดสอบการส่งงานต่อระหว่าง Agent หาก Reviewer ตรวจแล้วไม่ผ่าน (ไม่มีคอมเมนต์) จะส่งกลับไปให้ Coder แก้ไข

* **LangChain**: รันไฟล์ `agents_demo/handoff_langchain.py`
  * *สิ่งที่ควรสังเกต*: การส่งงานใช้วิธีส่งค่ากลับมาเก็บในตัวแปร และรัน Loop รอบถัดไป
* **LangGraph**: รันไฟล์ `agents_demo/handoff_langgraph.py`
  * *สิ่งที่ควรสังเกต*: การส่งงานถูกกำหนดด้วย Edges และสถานะทั้งหมดถูกเก็บใน `TypedDict` ชื่อ `TeamState`

**วิธีรัน**:

```bash
python agents_demo/handoff_langchain.py
python agents_demo/handoff_langgraph.py
```

---

### Use Case 3: ระบบวิเคราะห์ Specification (Multi-Expert Analysis)
จำลองการส่งไฟล์ Spec (จาก Confluence) ให้ทีม Agent 4 ด้านวิเคราะห์พร้อมกัน
1.  **Sequence Architect**: สร้าง PlantUML
2.  **DB Analyst**: ตรวจสอบผลกระทบฐานข้อมูล
3.  **3rd Party Integrator**: ตรวจสอบมาตรฐาน Interface
4.  **Compliance**: ตรวจสอบ Rule ของเอกสาร

**วิธีรัน**:
```bash
python spec_analysis/langchain_spec.py
python spec_analysis/langgraph_spec.py
```

---

## 📊 บทสรุป (Comparison)

อ่านรายละเอียดการเปรียบเทียบเชิงลึกได้ที่ไฟล์ [COMPARISON.md](./COMPARISON.md)

| Feature | LangChain | LangGraph |
| :--- | :--- | :--- |
| **Logic** | Imperative (Python Logic) | Declarative (Graph Schema) |
| **State** | Variable-based (Manual) | State-based (Automatic) |
| **Complexity** | จัดการยากเมื่อมี Loop ซับซ้อน | จัดการง่ายด้วย Nodes และ Edges |
| **Best For** | Pipeline สั้นๆ, RAG ง่ายๆ | Agents ที่ต้องคิดวนรอบ, งานทีม Agent |
