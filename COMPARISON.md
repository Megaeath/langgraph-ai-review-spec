# เปรียบเทียบ LangChain vs LangGraph

สรุปความแตกต่างจากการใช้ Usecase: **"การเขียนเนื้อหาและตรวจสอบความยาวแบบวนซ้ำ (Content Writer with Loop)"**

## 1. LangChain (Standard LCEL)

ใน `langchain_demo.py` เราใช้การสร้าง Chain แบบลำดับ (Linear) และใช้ Logic ของ Python พื้นฐานในการควบคุมการทำงาน

- **โครงสร้าง**: เป็นแบบ Directed Acyclic Graph (DAG) เป็นส่วนใหญ่ หรือการทำงานที่ไหลไปข้างหน้า
- **การวนซ้ำ (Looping)**: ต้องใช้คำสั่ง `while` หรือ `for` ของ Python มาครอบข้างนอก Chain อีกที
- **สถานะ (State)**: ต้องเก็บสถานะไว้ในตัวแปรข้างนอกเอง (เช่น `iterations`, `current_content`)
- **ความเหมาะสม**: เหมาะกับงานที่เป็นลำดับขั้นตอนชัดเจน (A -> B -> C)

## 2. LangGraph

ใน `langgraph_demo.py` เราสร้าง Graph ที่มี Node และ Edge ชัดเจน และมีสถานะ (State) ที่ส่งต่อกันในทุกขั้นตอน

- **โครงสร้าง**: เป็น Graph ที่สามารถวนกลับได้ (Cyclic Graph)
- **การวนซ้ำ (Looping)**: สามารถสร้าง Edge วนกลับไปที่ Node เดิมได้โดยตรงภายใต้เงื่อนไข (Conditional Edges)
- **สถานะ (State)**: มี `AgentState` ที่ควบคุมข้อมูลทั้งหมดที่ไหลอยู่ใน Graph ทำให้จัดการข้อมูลที่ซับซ้อนได้ง่าย
- **ความเหมาะสม**: เหมาะกับการสร้าง AI Agent ที่ต้องมีกระบวนการคิด วนซ้ำ ตรวจสอบ และแก้ไขตัวเอง (Iterative Reasoning)

## สรุป

| คุณสมบัติ | LangChain | LangGraph |
| :--- | :--- | :--- |
| **Flow** | Linear / Chain | Graph / Cyclic |
| **Logic Control** | Python Code (External) | Graph Edges (Internal) |
| **State Management** | Manual (Variable) | Automatic (State Schema) |
| **Use Case** | Simple Pipeline, RAG | Complex Agents, Self-Correction |

---

## 3. การทำงานระหว่าง Agent (Multi-Agent Handoff)

ในเคสนี้เราเปรียบเทียบการส่งงานจาก **Coder Agent** ไปยัง **Reviewer Agent** หากไม่ผ่านจะถูกส่งกลับ

### LangChain (`agents_demo/handoff_langchain.py`)

- เราต้องสร้าง Loop ใน Python เพื่อเรียกใช้ Agent ตัวแรก แล้วส่ง Output ไปให้ตัวที่สอง
- การ "ส่งกลับ" (Reject/Feedback Loop) คือการรัน Loop รอบใหม่ด้วยเงื่อนไข `if/else`
- ยิ่งมี Agent เยอะ Code ใน Python จะเริ่มซับซ้อนและจัดการสถานะ (Stage) ยากขึ้น

### LangGraph (`agents_demo/handoff_langgraph.py`)

- ใช้ **Nodes** แทนแต่ละ Agent และใช้ **Edges** ในการเชื่อมโยง
- การส่งงานต่อกันใช้ `add_edge("coder", "reviewer")`
- การส่งกลับเมื่อไม่ผ่านใช้ `add_conditional_edges` เพื่อเลือกเส้นทาง (Path) ว่าจะไปต่อหรือวนกลับไปแก้ไข
- ออกแบบได้เหมือน Flowchart (Workflows) ทำให้เห็นภาพรวมการทำงานของทีม Agent ได้ชัดเจนมาก

---

## 4. ระบบวิเคราะห์ Spec ขนาดใหญ่ (Multi-Expert Spec Analysis)
Use Case นี้คือการจำลองการวิเคราะห์ช่องโหว่และโครงสร้างจากเอกสารชุดใหญ่ (เช่น จาก Confluence)

### LangChain (`spec_analysis/langchain_spec.py`)
- ใช้ **`RunnableParallel`**: เป็นวิธีที่เร็วที่สุดในการสั่งให้ Agent หลายตัว (Sequence, DB, Compliance) ทำงานพร้อมกัน
- **Flow**: ข้อมูลไหลจากจุดเดียว (Fan-out) แล้วกลับมารวมกันที่จุดเดียว (Fan-in)
- **State**: ข้อมูลถูกส่งต่อเป็น Dictionary แบบชั่วคราว
- **ความง่าย**: เขียนง่ายมากสำหรับงานขนานที่ "จบในรอบเดียว"

### LangGraph (`spec_analysis/langgraph_spec.py`)
- ใช้ **Nodes & Shared State**: แต่ละ Agent คือหนึ่ง Node ที่มีหน้าที่เจาะจง
- **Flow**: สามารถออกแบบให้เป็นแบบขนานหรือลำดับขั้นตอนได้ชัดเจนกว่า หาก Agent ตัวที่ 2 จำเป็นต้องเห็นผลลัพธ์ของ Agent ตัวที่ 1 ก่อน ก็เขียน Edges เชื่อมได้ง่าย
- **State**: มี `reports` dictionary อยู่ใน `SpecState` ที่ถูกสะสมข้อมูลไปเรื่อยๆ (Persistent State)
- **การขยายผล**: หากต้องการเพิ่ม Agent "Reviewer" มาตรวจงานของ 4 คนแรกก่อนสรุป LangGraph จะทำได้ยืดหยุ่นกว่ามาก

| หัวข้อ | LangChain (Parallel) | LangGraph (Stateful Team) |
| :--- | :--- | :--- |
| **Parallel Execution** | ทำได้ง่ายด้วย `RunnableParallel` | ทำได้โดยใช้ `Send` หรือกำหนด Edges ขนาน |
| **Logic** | เน้นความเร็ว (Speed) | เน้นความละเอียดและขั้นตอน (Workflow) |
| **State Accumulation** | ต้องจัดการ Dict เอง | มี State Object ให้ใช้ร่วมกัน |
