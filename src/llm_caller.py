def call_llm(system_msg: str, query: str, model_used="gpt-oss:120b")->dict:
  
  #Lazy import of needed libraries
  import json
  from langchain_ollama import ChatOllama
  
  print("Local model used:", model_used)
  llm = ChatOllama(model=model_used, temperature=0, format="json", base_url="http://localhost:11439")

  messages = [
    {'role':'system', 'content':system_msg},
    {'role':'user', 'content':query}
  ]

  response = llm.invoke(messages)

  return json.loads(response.content)