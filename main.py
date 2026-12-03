from sources import getnews
from llm import filter_news, summarize
from delivery import send
from data import filter_seen, llmpass, save_sent, save_llm_summary, unsend


def main():
    row = unsend()
    for link, title, summary, text in row:
        if summary is None:
            try:
                summary = summarize(text)
                save_llm_summary(link, summary)
            except Exception as e: 
                print(type(e).__name__)
                continue
        msg = f"{title}\n\n{summary}\n\n{link}"
        message_id = send(msg)
        save_sent(link,message_id)
    news = getnews()
    new = filter_seen(news)
    if not new:   
        return
    filtered = filter_news(new)
    llmpass(new, filtered)  
    for item in filtered:
        try:
            summary = summarize(item["descript"])
            save_llm_summary(item["link"], summary)
        except Exception as e: 
            print(type(e).__name__)
            continue
        msg = f"{item['title']}\n\n{summary}\n\n{item['link']}"
        message_id = send(msg)
        save_sent(item["link"],message_id)
    

if __name__ == "__main__":
    main()