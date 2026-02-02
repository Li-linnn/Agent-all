import os
import requests
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP


mcp = FastMCP("react-tools")


def extract_bocha_answer(resp: dict) -> str:
    if not resp or resp.get("code") != 200:
        return f"错误: {resp.get('msg') if resp else '无响应'}"

    data = resp.get("data", {})
    items = data.get("webPages", {}).get("value", [])
    if not items:
        return "未找到搜索结果。"

    lines = []
    for i, item in enumerate(items[:3], 1):
        title = item.get("name", "")
        url = item.get("url", "")
        text = item.get("summary") or item.get("snippet") or ""
        lines.append(f"[{i}] {title}\n{text}\n{url}")

    return "\n\n".join(lines)


@mcp.tool()
def web_search(
    query: str,
    freshness: str = "noLimit",
    summary: bool = True,
    count: int = 50,
) -> str:
    """
    一个基于博查 Web Search API 的搜索工具。
    """
    try:
        print(f"🔍 正在执行 [Bocha] 网页搜索: {query}")
        load_dotenv()
        api_key = os.environ.get("BOCHA_API_KEY")
        if not api_key:
            return "错误: BOCHA_API_KEY 未在环境变量中配置。"

        url = "https://api.bochaai.com/v1/web-search"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        data = {
            "query": query,
            "freshness": freshness,
            "summary": summary,
            "count": count,
        }

        resp = requests.post(url, headers=headers, json=data, timeout=20)
        print(f"博查响应：------------------------\n {resp}")
        result = extract_bocha_answer(resp.json())
        print("--------------------筛选答案--------------------------------")
        return result
    except Exception as e:
        return f"搜索时发生错误: {e}"


@mcp.tool()
def get_weather(city: str) -> str:
    """
    通过调用 wttr.in API 查询真实的天气信息。
    """
    url = f"https://wttr.in/{city}?format=j1"

    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()

        current_condition = data["current_condition"][0]
        weather_desc = current_condition["weatherDesc"][0]["value"]
        temp_c = current_condition["temp_C"]

        return f"{city}当前天气:{weather_desc}，气温{temp_c}摄氏度"

    except requests.exceptions.RequestException as e:
        return f"错误:查询天气时遇到网络问题 - {e}"
    except (KeyError, IndexError) as e:
        return f"错误:解析天气数据失败，可能是城市名称无效 - {e}"


if __name__ == "__main__":
    mcp.run()
