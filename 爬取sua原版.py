import requests
from bs4 import BeautifulSoup
import time
import os
from urllib.parse import urljoin

BASE_URL = "https://sua.ac"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

#获取网页内容并解析成beautifulSoup对象，方便后续提取数据
def get_soup(url):#url接收参数
    #try-except异常捕获
    #try包裹可能出错的代码
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)#timeout超时时间，超过时间自动放弃请求
        resp.raise_for_status()#如果http响应状态码不是200，就主动抛出异常，进入except
        resp.encoding = 'utf-8'#手动设置响应内容，防止出现中文乱码
        return BeautifulSoup(resp.text, 'html.parser')#获取网页文本内容，并用py内置的html解析器，把html源码解析为一个
    except Exception as e:
        print(f"  请求失败 {url}: {e}")
        return None

def download_pdf(url, filename):#以流的方式下载pdf文件，支持大文件断点式写入
    try:
        print(f"    正在下载: {url}")
        resp = requests.get(url, headers=HEADERS, stream=True, timeout=30)
        resp.raise_for_status()
        
        with open(filename, 'wb') as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)
        
        file_size = os.path.getsize(filename)
        if file_size < 1024:
            os.remove(filename)
            return False
        
        print(f"    ✅ 已保存: {filename} ({file_size} bytes)")
        return True
    except Exception as e:
        print(f"    ❌ 下载失败: {e}")
        return False

def crawl_all():
    # 1. 获取首页所有竞赛链接
    index_url = f"{BASE_URL}/wiki/"
    home_soup = get_soup(index_url)
    if not home_soup:
        print("无法获取首页，程序退出")
        return
    
    contest_links = []
    h2 = home_soup.find('h2', string=lambda t: t and '竞赛列表' in t)
    if h2:
        ul = h2.find_next_sibling('ul')
        if ul:
            for a in ul.find_all('a', href=True):
                href = a['href']
                full_url = urljoin(f"{BASE_URL}/wiki/", href)
                contest_links.append(full_url)
    
    print(f"✅ 找到 {len(contest_links)} 个竞赛页面")
    
    # 2. 创建保存目录
    save_dir = 'sua_wiki_pdfs'
    os.makedirs(save_dir, exist_ok=True)
    os.chdir(save_dir)
    
    # 3. 遍历所有竞赛
    for idx, c_url in enumerate(contest_links, 1):
        if not c_url.endswith('/'):
            c_url += '/'
        
        contest_name = c_url.rstrip('/').split('/')[-1]
        print(f"\n📁 [{idx}/{len(contest_links)}] 检查竞赛: {contest_name}")
        
        # 获取竞赛页面
        c_soup = get_soup(c_url)
        if not c_soup:
            print(f"  ⚠️ 无法获取页面，跳过")
            continue
        
        # 在页面中查找所有PDF链接
        pdf_links = []
        for a in c_soup.find_all('a', href=True):
            href = a['href']
            if href.endswith('.pdf'):
                full_pdf_url = urljoin(c_url, href)
                pdf_links.append(full_pdf_url)
        
        if not pdf_links:
            print(f"  ⚠️ 未找到PDF链接")
            continue
        
        # 下载所有找到的PDF
        for pdf_url in pdf_links:
            # 根据PDF文件名生成保存文件名
            pdf_filename = pdf_url.split('/')[-1]
            save_filename = f"{contest_name}_{pdf_filename}"
            download_pdf(pdf_url, save_filename)
        
        time.sleep(1)
    
    print("\n🎉 批量下载完成！")

if __name__ == "__main__":
    crawl_all()