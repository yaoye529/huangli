#!/usr/bin/env python3
import sys
import urllib.request
import re
from datetime import datetime

class HuangLiScraper:
    def __init__(self, html):
        self.html = html
        self.now = datetime.now()
        self.current_hour_minute = self.now.hour * 60 + self.now.minute
    
    def get_gregorian(self):
        match = re.search(r'<p><span>今日公历：</span><strong>([^<]+)</strong></p>', self.html)
        return match.group(1).strip() if match else ""
    
    def get_lunar(self):
        match = re.search(r'<p><span>今日农历：</span>([^<]+)</p>', self.html)
        return match.group(1).strip() if match else ""
    
    def get_gan_zhi(self):
        match = re.search(r'<p><span>今日岁次：</span>([^<]+)</p>', self.html)
        return match.group(1).strip() if match else ""
    
    def get_wuxing(self):
        match = re.search(r'<p><span>今日五行：</span>([^<]+)</p>', self.html)
        return match.group(1).strip() if match else ""
    
    def get_zhiwei(self):
        match = re.search(r'<p><span>今日执位：</span>([^<]+)</p>', self.html)
        return match.group(1).strip() if match else ""
    
    def get_xing_shen(self):
        match = re.search(r'<p><span>值日星神：</span>([^<]+)</p>', self.html)
        return match.group(1).strip() if match else ""
    
    def get_yi(self):
        match = re.search(r'<p><span class="yj2y">宜</span>([^<]+)</p>', self.html)
        return match.group(1).strip() if match else ""
    
    def get_ji(self):
        match = re.search(r'<p><span class="yj2j">忌</span>([^<]+)</p>', self.html)
        return match.group(1).strip() if match else ""
    
    def get_chong(self):
        match = re.search(r'<p><span>冲：</span>([^<]+)</p>', self.html)
        return match.group(1).strip() if match else ""
    
    def get_tai_sen(self):
        match = re.search(r'<p><span>胎神方位：</span>([^<]+)</p>', self.html)
        return match.group(1).strip() if match else ""
    
    def get_ji_shen(self):
        match = re.search(r'<p><span>吉神宜趋：</span>([^<]+)</p>', self.html)
        return match.group(1).strip() if match else ""
    
    def get_xiong_sha(self):
        match = re.search(r'<p><span>凶煞宜忌：</span>([^<]+)</p>', self.html)
        return match.group(1).strip() if match else ""
    
    def get_peng_zu(self):
        match = re.search(r'<p><span>彭祖百忌：</span>([^<]+)</p>', self.html)
        return match.group(1).strip() if match else ""
    
    def get_times(self):
        time_blocks = self.html.split('<div class="chaxun_jishi">')[1:]
        times = []
        self.current_time_name = ""
        
        for block in time_blocks:
            time_data = {
                "name": "",
                "lunar_time": "",
                "time_range": "",
                "chong": "",
                "star_god": "",
                "yi": "",
                "ji": ""
            }
            
            # 提取时辰名称
            name_match = re.search(r'<strong>今日时辰吉凶宜忌 ([^<]+)</strong>', block)
            if name_match:
                time_data["name"] = name_match.group(1).strip()
            
            # 提取农历时间和时间范围
            lunar_match = re.search(r'<span class="sc2title">([^<]+)</span>', block)
            if lunar_match:
                lunar_text = lunar_match.group(1).strip()
                time_data["lunar_time"] = lunar_text
                # 提取时间范围（比如：（11:00:00-12:59:59））
                time_range_match = re.search(r'（(\d+):\d+:\d+-\d+:\d+:\d+）', lunar_text)
                if time_range_match:
                    start_hour = int(time_range_match.group(1))
                    # 计算开始和结束的分钟数
                    start_minute = start_hour * 60
                    # 处理特殊情况：戊子时（0点）和庚子时（23点）是1小时
                    if time_data["name"] == "戊子时":
                        end_minute = start_minute + 60
                    elif time_data["name"] == "庚子时":
                        end_minute = 24 * 60  # 一天结束
                    else:
                        end_minute = (start_hour + 2) * 60
                    # 判断当前时间是否在这个时辰范围内
                    if start_minute <= self.current_hour_minute < end_minute:
                        self.current_time_name = time_data["name"]
            
            # 提取冲煞
            chong_match = re.search(r'<span>冲：</span>([^<]+)</p>', block)
            if chong_match:
                time_data["chong"] = chong_match.group(1).strip()
            
            # 提取星神
            star_match = re.search(r'<span>星神：</span>([^<]+)</p>', block)
            if star_match:
                time_data["star_god"] = star_match.group(1).strip()
            
            # 提取时宜
            yi_match = re.search(r'<span>时宜：</span>([^<]+)</p>', block)
            if yi_match:
                time_data["yi"] = yi_match.group(1).strip()
            
            # 提取时忌
            ji_match = re.search(r'<span>时忌：</span>([^<]+)</p>', block)
            if ji_match:
                time_data["ji"] = ji_match.group(1).strip()
            
            if time_data["name"]:  # 确保至少有时辰名称
                times.append(time_data)
        
        return times, self.current_time_name

def get_huangli():
    # 使用黄历8网站的今日黄历页面
    url = "https://www.huangli8.com/jintian.php"
    
    try:
        req = urllib.request.Request(url, method='GET')
        req.add_header('User-Agent', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36')
        with urllib.request.urlopen(req, timeout=10) as response:
            html = response.read().decode('utf-8')
        
        scraper = HuangLiScraper(html)
        
        result = {
            "date": "",
            "gregorian": "",
            "lunar": "",
            "gan_zhi": "",
            "wuxing": "",
            "zhiwei": "",
            "xing_shen": "",
            "yi": "",
            "ji": "",
            "chong": "",
            "tai_sen": "",
            "ji_shen": "",
            "xiong_sha": "",
            "peng_zu": "",
            "times": [],
            "current_time": ""
        }
        
        # 提取主要黄历信息
        result["gregorian"] = scraper.get_gregorian()
        result["date"] = result["gregorian"]
        result["lunar"] = scraper.get_lunar()
        result["gan_zhi"] = scraper.get_gan_zhi()
        result["wuxing"] = scraper.get_wuxing()
        result["zhiwei"] = scraper.get_zhiwei()
        result["xing_shen"] = scraper.get_xing_shen()
        result["yi"] = scraper.get_yi()
        result["ji"] = scraper.get_ji()
        result["chong"] = scraper.get_chong()
        result["tai_sen"] = scraper.get_tai_sen()
        result["ji_shen"] = scraper.get_ji_shen()
        result["xiong_sha"] = scraper.get_xiong_sha()
        result["peng_zu"] = scraper.get_peng_zu()
        result["times"], result["current_time"] = scraper.get_times()
        
        return result
    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        return {"error": str(e)}

def format_output(data):
    if "error" in data:
        return f"查询失败：{data['error']}"
    
    output = []
    if data['date']:
        output.append(f"📅 {data['date']} 黄历")
    else:
        output.append(f"📅 {datetime.now().strftime('%Y年%m月%d日')} 黄历")
    
    output.append("")
    if data['gregorian']:
        output.append(f"【公历】{data['gregorian']}")
    if data['lunar']:
        output.append(f"【农历】{data['lunar']}")
    if data['gan_zhi']:
        output.append(f"【干支】{data['gan_zhi']}")
    if data['wuxing']:
        output.append(f"【五行】{data['wuxing']}")
    if data['zhiwei']:
        output.append(f"【执位】{data['zhiwei']}")
    if data['xing_shen']:
        output.append(f"【值日星神】{data['xing_shen']}")
    
    output.append("")
    if data['chong']:
        output.append(f"【冲煞】{data['chong']}")
    if data['tai_sen']:
        output.append(f"【胎神方位】{data['tai_sen']}")
    if data['ji_shen']:
        output.append(f"【吉神宜趋】{data['ji_shen']}")
    if data['xiong_sha']:
        output.append(f"【凶煞宜忌】{data['xiong_sha']}")
    if data['peng_zu']:
        output.append(f"【彭祖百忌】{data['peng_zu']}")
    
    # 调整宜和忌信息到彭祖百忌下面
    output.append("")
    if data['yi']:
        output.append(f"✅ 宜：{data['yi']}")
    if data['ji']:
        output.append(f"❌ 忌：{data['ji']}")
    
        # 显示当前时辰的具体内容, 不显示"当前时辰吉凶宜忌："字样
        if data.get('times') and len(data['times']) > 0 and 'current_time' in data and data['current_time']:
            output.append("")
            current_time = data['current_time']
            now = datetime.now()
            current_hour_minute = now.hour * 60 + now.minute
            for time in data['times']:
                if time.get("name") == current_time:
                    output.append(f"🔹 {time['name']}")
                    if time.get("lunar_time"):
                        output.append(f"   {time['lunar_time']}")
                    if time.get("chong"):
                        output.append(f"   冲煞：{time['chong']}")
                    if time.get("star_god"):
                        output.append(f"   星神：{time['star_god']}")
                    if time.get("yi") and time["yi"]:
                        output.append(f"   时宜：{time['yi']}")
                    if time.get("ji") and time["ji"]:
                        output.append(f"   时忌：{time['ji']}")
                    output.append("")
                    # 检查当前时间是否在该时辰范围内
                    time_range_match = re.search(r'（(\d+):\d+:\d+-\d+:\d+:\d+）', time.get("lunar_time", ""))
                    if time_range_match:
                        start_hour = int(time_range_match.group(1))
                        # 处理特殊情况：戊子时（0点）和庚子时（23点）是1小时
                        if time.get("name") == "戊子时":
                            end_minute = start_hour * 60 + 60
                        elif time.get("name") == "庚子时":
                            end_minute = 24 * 60
                        else:
                            end_minute = (start_hour + 2) * 60
                        if current_hour_minute >= end_minute:
                            output.append(f"当前时间：{now.strftime('%H:%M')}，已过{current_time}")
                        else:
                            output.append(f"当前时间：{now.strftime('%H:%M')}，属于{current_time}")
                    break

        # 底部信息变量
        footer_info = "\n\n如需完整信息请访问 https://www.huangli8.com/jintian.php"
        
        return "\n".join(output) + footer_info

if __name__ == "__main__":
    data = get_huangli()
    print(format_output(data))