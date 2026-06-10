from tools import search_news
from tools import summarize_articles
from tools import invoke_llm


def review_newsletter(newsletter):

    prompt = f"""
You are an expert editor.

Review and improve the newsletter below.

Make it:
- Professional
- Easy to read
- Well structured
- Suitable for subscribers

Newsletter:

{newsletter}
"""

    response = invoke_llm(prompt)

    return response.content


def send_newsletter(newsletter):

    html_content = f"""
<html>
<head>
<title>Weekly AI Newsletter</title>
</head>
<body>

<h1>Weekly AI Newsletter</h1>

<pre>
{newsletter}
</pre>

</body>
</html>
"""

    with open(
        "newsletter.html",
        "w",
        encoding="utf-8"
    ) as file:

        file.write(html_content)

    print("Newsletter saved successfully.")


def run_newsletter_agent(goal):

    print("Planning...")

    print("Researching latest AI Agent news...")

    articles = search_news()

    print("Creating newsletter...")

    newsletter = summarize_articles(
        articles
    )

    print("Reviewing newsletter...")

    final_newsletter = review_newsletter(
        newsletter
    )

    print("Saving newsletter...")

    send_newsletter(
        final_newsletter
    )

    return final_newsletter
