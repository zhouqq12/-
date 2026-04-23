from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import random

# ------------ 配置信息 ------------
novel_id = 8413560
base_url = "https://www.jjwxc.net/onebook.php?novelid="
save_path = r"D:\新建文件夹\平平无奇的Alpha_免费章节.txt"

# 登录后的Cookie（直接复制，和之前的一样）
cookie_str = "smidV2=20260120112118ef2390d17668b68cce4fb3a040c024be006e699cd4fd7c190; testcookie=yes; Hm_lvt_bc3b748c21fe5cf393d26c12b2c38d99=1776949284; HMACCOUNT=341A14D9BF50E7D7; timeOffset_o=-1730.60009765625; Hm_lvt_7d86eb847ecfd3c972fa457a6abaa0da=1776949304; token=NzY3MDM1OTJ8YTUzYjk0MjRhNWEzZDVjOTAwMzNkMjBmNDI1Nzg4ZjF8fHx8MTI5NjAwfDF8fHzlvq7kv6HnlKjmiLd8MHx3ZWl4aW58MXwwfHx8NzY3MDM1OTItMDM%3D; JJSESS=%7B%22clicktype%22%3A%22%22%2C%22sidkey%22%3A%22Y9ypEgt2RUHxsiwhzcNm6Xd0QuKr1beWIZnk%22%7D; bbsnicknameAndsign=1%257E%2529%2524; bbstoken=NzY3MDM1OTJfMF9lZTg3ZmFhY2MzNWZlZDcxNjFjZTZhNWYyYzg3MjYxNV8xX19fMQ%3D%3D; reader_nickname=%u610F%u4E49; Hm_lpvt_7d86eb847ecfd3c972fa457a6abaa0da=1776951130; Hm_lpvt_bc3b748c21fe5cf393d26c12b2c38d99=1776951130; JJEVER=%7B%22shumeideviceId%22%3A%22WHJMrwNw1k/FkJ5uMCo35hQfxRNcrZFqlU4KXEPvQWyr7uQm5zoBSW6dtGB9ACchiBfasPrfwO/DNuRaibgS0Nkb2hUZzUSvPdCW1tldyDzmQI99+chXEiieLeDCr0jhY9lCUKKcsmkSqmJzoPeggwzYmmmXo8LlTkQE5YcNLqNriNYPfoOP/bhgOtbg3cyxvFRRuSg/X1FURTkAd7H/eWivo2hHlBwC+kDu7C0glLOoi1oGcweQNsMzBSykKSzAgfUGgIqCuSLQ%3D1487582755342%22%2C%22fenzhan%22%3A%22noyq%22%2C%22lastCheckLoginTimePc%22%3A1776949956%2C%22sms_total%22%3A4%7D"
# ---------------------------------

# 1. 启动浏览器
driver = webdriver.Chrome()
driver.get(base_url + str(novel_id))

# 2. 把Cookie添加到浏览器里，模拟登录
driver.delete_all_cookies()
cookies = []
for part in cookie_str.split("; "):
    if "=" in part:
        name, value = part.split("=", 1)
        cookies.append({"name": name, "value": value, "domain": ".jjwxc.net"})

for cookie in cookies:
    driver.add_cookie(cookie)

# 3. 刷新页面，确认登录
driver.refresh()
time.sleep(3)

# 4. 获取章节列表
chapter_list = []
chapter_table = driver.find_element(By.ID, "oneboolt")
rows = chapter_table.find_elements(By.TAG_NAME, "tr")
for row in rows:
    cols = row.find_elements(By.TAG_NAME, "td")
    if len(cols) >= 2:
        try:
            chapter_link = cols[1].find_element(By.TAG_NAME, "a")
            chapter_url = chapter_link.get_attribute("href")
            chapter_title = chapter_link.text.strip()
            chapter_list.append((chapter_title, chapter_url))
        except:
            pass

print(f"✅ 共找到 {len(chapter_list)} 个章节")

# 5. 爬取每一章内容
novel_content = []
for idx, (title, url) in enumerate(chapter_list, 1):
    print(f"正在爬取第 {idx}/{len(chapter_list)} 章：{title}")
    success = False
    
    try:
        # 打开章节页面
        driver.get(url)
        # 等待正文加载完成
        content_div = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "content"))
        )
        # 获取正文
        content = content_div.text.strip()
        # 清理广告文字
        content = content.replace("本章由晋江文学城网友上传，仅供试阅，支持正版请前往晋江文学城阅读。", "").strip()
        novel_content.append(f"【{title}】\n{content}\n\n")
        print(f"✅ 爬取成功")
        success = True
    except Exception as e:
        print(f"❌ 爬取失败：{e}")
        novel_content.append(f"【{title}】\n（章节内容获取失败）\n\n")
    
    # 随机延迟，模拟人浏览
    time.sleep(random.uniform(2, 5))

# 6. 关闭浏览器，保存文件
driver.quit()
with open(save_path, "w", encoding="utf-8") as f:
    f.writelines(novel_content)

print(f"🎉 爬取完成！文件已保存到：{save_path}")