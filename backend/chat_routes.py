from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from auth import get_current_user
from database import get_connection
from ai_service import generate_response
from environment_memory import save_environment, get_customer_environment

router = APIRouter(prefix='/chat', tags=['AI Chat'])

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=5000)
    use_memory: bool = True

@router.post('/send')
def send_message(data: ChatRequest, user=Depends(get_current_user)):
    message = data.message.strip()
    if not message:
        raise HTTPException(400, 'Message cannot be empty')
    try:
        result = generate_response(user_id=user['id'], customer_name=user['name'], message=message, use_memory=data.use_memory)
    except Exception:
        raise HTTPException(503, 'AI service is temporarily unavailable. Please try again.') from None
    defaults = {'sentiment':'Unknown','frustration':'Unknown','frustration_score':None,'suggested_priority':'Medium','response_tone':'','sentiment_reason':'','sentiment_status':'unavailable'}
    sentiment = {k:result.get(k,v) for k,v in defaults.items()}
    conn = get_connection()
    try:
        cursor = conn.execute('''INSERT INTO chats (user_id,message,response,memory_used,sentiment,frustration,frustration_score,suggested_priority,response_tone,sentiment_reason,analysis_status) VALUES (?,?,?,?,?,?,?,?,?,?,?)''', (user['id'],message,result['response'],int(data.use_memory and result.get('memory_used',False)),*sentiment.values()))
        chat_id = cursor.lastrowid
        conn.commit()
    finally:
        conn.close()
    learning = {'items':[], 'total':0,'memory_saved':0,'status':'disabled'}
    if data.use_memory:
        try:
            learning = save_environment(user_id=user['id'],chat_id=chat_id,message=message)
        except Exception:
            learning['status'] = 'unavailable'
    evidence = result.get('memory_evidence',[]) if data.use_memory else []
    if not isinstance(evidence,list):
        evidence = []
    output = {'chat_id':chat_id,'customer':user['name'],'message':message,'response':result['response'],'memory_enabled':data.use_memory,'environment_learning':learning,**sentiment,'memory_evidence':evidence,'evidence_count':len(evidence),'evidence_status':result.get('evidence_status','unavailable') if data.use_memory else 'disabled'}
    for prefix, collection in [('memory','memories'),('environment','environment'),('ticket_history','tickets')]:
        output[collection] = result.get(collection,[]) if data.use_memory else []
        output[prefix+'_used'] = bool(data.use_memory and result.get(prefix+'_used',False))
        output[prefix+'_count'] = result.get(prefix+'_count',0) if data.use_memory else 0
        output[prefix+'_status'] = result.get(prefix+'_status','unavailable') if data.use_memory else 'disabled'
    output['conversation_context_count'] = result.get('conversation_context_count',0) if data.use_memory else 0
    output['conversation_context_status'] = result.get('conversation_context_status','unavailable') if data.use_memory else 'disabled'
    return output

@router.get('/history')
def chat_history(user=Depends(get_current_user)):
    conn = get_connection()
    try:
        records = conn.execute('''SELECT id,message,response,memory_used,sentiment,frustration,frustration_score,suggested_priority,response_tone,sentiment_reason,analysis_status AS sentiment_status,created_at FROM chats WHERE user_id=? ORDER BY id DESC LIMIT 100''',(user['id'],)).fetchall()
        history = [dict(record) for record in records]
        return {'customer':user['name'],'total':len(history),'history':history,'chats':history}
    finally:
        conn.close()

@router.get('/environment')
def customer_environment(user=Depends(get_current_user)):
    records = get_customer_environment(user['id'])
    synced = sum(1 for record in records if record['memory_saved']==1)
    return {'customer':user['name'],'total':len(records),'hindsight_synced':synced,'pending_sync':len(records)-synced,'environment':records}
