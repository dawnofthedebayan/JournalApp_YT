import sqlite3 
from typing import TypedDict, List 
from datetime import datetime, timedelta 
from langgraph.graph import StateGraph, START, END 
from langchain_openai import ChatOpenAI 

from IPython.display import Image, display



# -- State Schema -- 
class WeeklyState(TypedDict): 
    week_start: datetime 
    week_end: datetime 
    week_summary: str 
    raw_logs: List[str | None] 


# -- Node 1: Fetch Logs -- 
def fetch_logs(state: WeeklyState) -> WeeklyState: 
    # calculate the week start and end dates 
    end_date = datetime.now() 
    start_date = end_date - timedelta(days=7) 
    

    # Query Local DB 
    conn = sqlite3.connect("my_journal.db") 
    cursor = conn.cursor() 


    query = """
    SELECT entry_date, content 
    FROM journal_entries 
    WHERE entry_date BETWEEN ? AND ? 
    ORDER BY entry_date ASC 
    """

    cursor.execute(query, (start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"))) 
    logs = cursor.fetchall() 
    conn.close() 
    
    

    # Format logs for the LLM 
    formatted_logs = [f"Date: {log[0]}\nEntry: {log[1]}\n\n" for log in logs]

    return {
        "raw_logs": formatted_logs, 
        "week_start": start_date.strftime("%Y-%m-%d"), 
        "week_end": end_date.strftime("%Y-%m-%d"), 
    }



# -- Node 2: Generate Summary --  
def summarize_node(state:WeeklyState) -> WeeklyState: 
    
    if not state["raw_logs"]:
        return {"final_summary": f"No entries found for this week from {state['week_start']} to {state['week_end']}"}
    
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7) 

    prompt = f"""
    You are a helpful assistant that summarizes a week's worth of journal entries. 
    Here are the entries for the week of {state['week_start']} to {state['week_end']}: 
    {state['raw_logs']}

    Please write a weekly summary that: 
    1. Highlights the key themes and patterns in the entries 
    2. Provides insights and analysis based on the entries 
    3. Offers actionable recommendations for improvement 
    4. Ends with a 1-sentence reflection on the week
    """

    response = llm.invoke(prompt) 

    return {"week_summary": response.content}

# Build the graph 
builder = StateGraph(WeeklyState) 
builder.add_node(fetch_logs, "fetch_logs")
builder.add_node(summarize_node, "summarize_node")

builder.add_edge(START, "fetch_logs")
builder.add_edge("fetch_logs", "summarize_node")
builder.add_edge("summarize_node", END)

graph = builder.compile()

# draw the graph as a PNG and save it  locally 
png_bytes = graph.get_graph().draw_mermaid_png()
with open("journal_graph.png", "wb") as f:
    f.write(png_bytes)
display(Image(filename="journal_graph.png"))

# save the mermaid source code
mermaid_code = graph.get_graph().draw_mermaid()
with open("journal_graph.mmd", "w") as f:
    f.write(mermaid_code)

