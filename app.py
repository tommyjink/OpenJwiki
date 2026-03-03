import os
import platform
import markdown
import asyncio
import aiofiles  
from quart import Quart, render_template, request, Response, stream_with_context
from openai import AsyncOpenAI  

app = Quart(__name__)


WIKI_DIR = r"WINDOWS DIR" if platform.system()=='Windows' else r"MACDIR"
OPENAI_API_KEY = "YOUR API KEY"
OPENAI_BASE_URL = "BASE URL"
OPENAI_MODEL = "MODEL NAME"


client = AsyncOpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)

def render_markdown(content):
    """解析 Markdown"""
    return markdown.markdown(content, extensions=["fenced_code", "extra", "tables", "codehilite"])

async def load_chatbots():
    """异步加载机器人配置"""
    chatbots = {}
    if not os.path.exists(WIKI_DIR):
        return chatbots
    
    files = [f for f in os.listdir(WIKI_DIR) if f.endswith(".txt")]
    for file in files:
        bot_name = file[:-4]
        try:
            async with aiofiles.open(os.path.join(WIKI_DIR, file), mode="r", encoding="utf-8") as f:
                chatbots[bot_name] = await f.read()
        except Exception:
            continue
    return chatbots

@app.route('/')
async def index():
    files = [f[:-3] for f in os.listdir(WIKI_DIR) if f.endswith(".md")]
    chatbots = await load_chatbots()
    return await render_template("index.html", title="首页", files=files, content=None, query=None, background_image=None, chatbots=chatbots.keys())

@app.route('/<name>')
async def page(name):
    filepath = os.path.join(WIKI_DIR, name + ".md")
    if not os.path.exists(filepath):
        return "<h1>404 Not Found</h1>", 404
    
    async with aiofiles.open(filepath, mode="r", encoding="utf-8") as f:
        lines = await f.readlines()
        
    background_image = None
    if lines and lines[0].startswith('__image:'):
        background_image = lines[0].split('__image:')[1].strip()
        content = ''.join(lines[1:])
    else:
        content = ''.join(lines)
    
    content = render_markdown(content)
    return await render_template("index.html", title=name, content=content, files=None, query=None, background_image=background_image)

@app.route('/search')
async def search():
    query = request.args.get('q', '')
    all_files = [f[:-3] for f in os.listdir(WIKI_DIR) if f.endswith(".md")]
    name_matches = [file for file in all_files if query.lower() in file.lower()]
    content_matches = []
    
    for file in all_files:
        if file in name_matches:
            continue
        filepath = os.path.join(WIKI_DIR, file + ".md")
        try:
            async with aiofiles.open(filepath, mode="r", encoding="utf-8") as f:
                content = await f.read()
                if query.lower() in content.lower():
                    content_matches.append(file)
        except Exception:
            continue
            
    results = name_matches + content_matches
    return await render_template("index.html", title="搜索结果", files=results, content=None, query=query, background_image=None)

@app.route('/chatbot/<bot_name>')
async def chatbot_page(bot_name):
    chatbots = await load_chatbots()
    if bot_name not in chatbots:
        return "<h1>404 Not Found</h1>", 404
    return await render_template("chatbot.html", title=f"聊天机器人 - {bot_name}", bot_name=bot_name, background_image=None)

@app.route('/chatbot/<bot_name>/answer')
async def chatbot_answer(bot_name):
    chatbots = await load_chatbots()
    if bot_name not in chatbots:
        return {"answer": "未找到该聊天机器人"}, 404
        
    question = request.args.get('question', '')

    @stream_with_context
    async def generate():
        try:
            
            response = await client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {'role': 'system', 'content': chatbots[bot_name] + "，注意使用markdown"},
                    {'role': 'user', 'content': question}
                ],
                stream=True
            )
            async for chunk in response:
                if chunk.choices[0].delta.content is not None:
                    x = chunk.choices[0].delta.content
                    
                    x_formatted = x.replace("\n", " <br> ")
                    yield f"data: {x_formatted}\n\n"
            
            yield "data: [DONE]\n\n"
        except Exception as e:
            yield f"data: 调用 OpenAI API 出错: {str(e)}\n\n"
            yield "data: [DONE]\n\n"

    return Response(generate(), mimetype='text/event-stream')

if __name__ == '__main__':
    
    app.run(debug=False, host='0.0.0.0', port=8087)
