import re
import requests
import json
import time
import pandas as pd
from bs4 import BeautifulSoup
from urllib3.exceptions import InsecureRequestWarning
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)


def get_last_page_num(target_url):

    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    }
    response = requests.get(
        target_url, headers=headers, timeout=10, verify=False)
    response.raise_for_status()
    html_content = response.text
    soup = BeautifulSoup(html_content, 'lxml')
    max_page = 1
    pagination = soup.find('ul', class_='pagination')
    if pagination:
        page_items = pagination.find_all('li', class_='page-item')
        for item in page_items:
            link = item.find('a')
            if link and link.get('href'):
                href = link.get('href')
                page_match = re.search(r'page=(\d+)', href)
                if page_match:
                    page_num = int(page_match.group(1))
                    max_page = max(max_page, page_num)

    last_page_num = str(max_page)
    return last_page_num


def fetch_job_vacancies_from_page_url(url):

    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    }

    try:
        print("🔍 正在抓取網頁內容...")
        response = requests.get(url, headers=headers, timeout=10, verify=False)
        response.raise_for_status()
        html_content = response.text
        print("✅ 成功抓取到網頁內容！")

        soup = BeautifulSoup(html_content, 'lxml')
        vacancies_list = []

        table_body = soup.find('table', class_='dTable').find('tbody')
        rows = table_body.find_all('tr')
        for row in rows:
            relative_link = row.get('data-vacurl')
            if not relative_link:
                continue  # 如果找不到連結，跳過這一列

            full_link = f"https://hr.k12ea.gov.tw{relative_link}"

            cols = row.find_all('td')
            if len(cols) >= 4:
                area = cols[0].text.strip()
                school_name = cols[1].text.strip()
                subject = cols[2].text.strip()
                edu_level = cols[3].text.strip()

                job_data = {
                    "地區": area,
                    "學校名稱": school_name,
                    "領域(科目)": subject,
                    "教育級別": edu_level,
                    "職缺連結": full_link
                }
                vacancies_list.append(job_data)
        print(f"📄 共找到 {len(vacancies_list)} 筆職缺資料。")
        return vacancies_list
    except Exception as e:
        print(f"❌ 抓取職缺資料時發生錯誤：{e}")
        return []


def fetch_job_vacancies_from_job_url(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    try:
        response = requests.get(url, headers=headers, timeout=10, verify=False)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        job_details = {}
        main_table = soup.find("table", class_="muTable")
        for row in main_table.find_all("tr"):
            header_tag = row.find("th")
            data_tag = row.find("td")
            if header_tag and data_tag:
                header_text = header_tag.get_text(
                    strip=True).replace('：', '')
                if "刊登日期" in header_text:
                    job_details["publication_date"] = data_tag.get_text(
                        strip=True)
                elif "職缺編號" in header_text:
                    job_details["vacancy_id"] = data_tag.get_text(strip=True)
                elif "學校代碼" in header_text:
                    job_details["school_code"] = data_tag.get_text(strip=True)
                elif "學校名稱" in header_text:
                    job_details["school_name"] = data_tag.get_text(strip=True)
                elif "學校地址" in header_text:
                    job_details["school_address"] = data_tag.get_text(
                        strip=True)
                elif "地區" in header_text:
                    job_details["area"] = data_tag.get_text(strip=True)
                elif "職缺類型" in header_text:
                    job_details["job_type"] = data_tag.get_text(strip=True)
                elif "教育級別" in header_text:
                    job_details["education_level"] = data_tag.get_text(
                        strip=True)
                elif "聘任期間" in header_text:
                    period = data_tag.get_text(strip=True)
                    start_date = period.split('~')[0]
                    end_date = period.split('~')[1] if '~' in period and len(
                        period.split('~')[1]) > 0 else None
                    job_details["employment_period_start"] = start_date
                    job_details["employment_period_end"] = end_date
                elif "聯絡人" in header_text:
                    job_details["contact_person"] = data_tag.get_text(
                        strip=True)
                elif "聯絡電話" in header_text:
                    job_details["contact_phone"] = data_tag.get_text(
                        strip=True)
                elif "Email" in header_text:
                    job_details["contact_email"] = data_tag.get_text(
                        strip=True)
                elif "相關連結" in header_text:
                    job_details["related_links"] = data_tag.get_text(
                        strip=True)
                elif "職缺描述" in header_text:
                    job_details["job_description"] = data_tag.get_text(
                        strip=True)

                elif "領域" in header_text:
                    vacancies = []
                    vacancy_table = data_tag.find("table")
                    if vacancy_table:
                        for vacancy_row in vacancy_table.find("tbody").find_all("tr"):
                            cols = vacancy_row.find_all("td")
                            if len(cols) == 5:
                                apply_link = cols[4].find('a')
                                vacancies.append({
                                    "field": cols[0].get_text(strip=True),
                                    "position": cols[1].get_text(strip=True),
                                    "count": int(cols[2].get_text(strip=True)),
                                    "status": cols[3].get_text(strip=True),
                                    "apply_link": apply_link['href'] if apply_link else None
                                })
                    job_details["vacancies"] = vacancies
                elif "職缺招次" in header_text:
                    rounds = []
                    round_table = data_tag.find("table")
                    if round_table:
                        for round_row in round_table.find("tbody").find_all("tr"):
                            cols = round_row.find_all("td")
                            if len(cols) == 2:
                                audition_date_text = cols[1].get_text(
                                    strip=True)
                                audition_date = audition_date_text.replace(
                                    '甄試日期：', '')
                                rounds.append({
                                    "round": cols[0].get_text(strip=True),
                                    "audition_date": audition_date
                                })
                    job_details["recruitment_rounds"] = rounds

        return job_details

    except requests.exceptions.RequestException as e:
        print(f"請求發生錯誤: {e}")
        return None
    except Exception as e:
        print(f"處理過程中發生錯誤: {e}")
        return None


def flatten_job_data(job_data_list):
    """將巢狀的職缺資料展平為適合CSV的格式"""
    flattened_data = []

    for job_json in job_data_list:
        if job_json is None:
            continue

        # 基本資訊
        base_info = {
            'publication_date': job_json.get('publication_date', ''),
            'vacancy_id': job_json.get('vacancy_id', ''),
            'school_code': job_json.get('school_code', ''),
            'school_name': job_json.get('school_name', ''),
            'school_address': job_json.get('school_address', ''),
            'area': job_json.get('area', ''),
            'job_type': job_json.get('job_type', ''),
            'education_level': job_json.get('education_level', ''),
            'employment_period_start': job_json.get('employment_period_start', ''),
            'employment_period_end': job_json.get('employment_period_end', ''),
            'contact_person': job_json.get('contact_person', ''),
            'contact_phone': job_json.get('contact_phone', ''),
            'contact_email': job_json.get('contact_email', ''),
            'related_links': job_json.get('related_links', ''),
            'job_description': job_json.get('job_description', '')
        }

        # 處理職缺資訊和招次資訊
        vacancies = job_json.get('vacancies', [])
        recruitment_rounds = job_json.get('recruitment_rounds', [])

        # 如果沒有職缺資訊，就只建立一筆基本資料
        if not vacancies:
            row = base_info.copy()
            # 添加招次資訊
            if recruitment_rounds:
                round_info = recruitment_rounds[0]  # 取第一個招次
                row['recruitment_round'] = round_info.get('round', '')
                row['audition_date'] = round_info.get('audition_date', '')
            else:
                row['recruitment_round'] = ''
                row['audition_date'] = ''

            row['vacancy_field'] = ''
            row['vacancy_position'] = ''
            row['vacancy_count'] = ''
            row['vacancy_status'] = ''
            row['apply_link'] = ''
            flattened_data.append(row)
        else:
            # 為每個職缺建立一筆資料
            for vacancy in vacancies:
                row = base_info.copy()
                row['vacancy_field'] = vacancy.get('field', '')
                row['vacancy_position'] = vacancy.get('position', '')
                row['vacancy_count'] = vacancy.get('count', '')
                row['vacancy_status'] = vacancy.get('status', '')
                row['apply_link'] = vacancy.get('apply_link', '')

                # 添加招次資訊
                if recruitment_rounds:
                    round_info = recruitment_rounds[0]  # 取第一個招次
                    row['recruitment_round'] = round_info.get('round', '')
                    row['audition_date'] = round_info.get('audition_date', '')
                else:
                    row['recruitment_round'] = ''
                    row['audition_date'] = ''

                flattened_data.append(row)

    return flattened_data


def save_to_csv(data, filename):
    """將資料儲存為CSV檔案"""
    df = pd.DataFrame(data)
    df.to_csv(filename, index=False, encoding='utf-8-sig')
    print(f"✅ 資料已儲存至 {filename}")


def main():

    target_url = "https://hr.k12ea.gov.tw/ecehr/JobVacancy?CountyCode=63000&DistrictCode=63000010"
    # target_url = "https://hr.k12ea.gov.tw/ecehr/JobVacancy"
    # target_url = "https://hr.k12ea.gov.tw/ecehr/JobVacancy?CountyCode=63000"

    last_page_num = get_last_page_num(target_url)
    last_page_num = int(last_page_num)
    job_urls = []
    for page in range(1, last_page_num + 1):
        time.sleep(1)
        final_url = target_url + f"&page={page}"
        print(f"🔄 正在處理第 {page} 頁...")
        job_vacancies = fetch_job_vacancies_from_page_url(final_url)
        job_urls.extend([job['職缺連結']
                        for job in job_vacancies if '職缺連結' in job])

    job_data = []
    print(f"📊 總共找到 {len(job_urls)} 個職缺連結，開始抓取詳細資料...")

    for i, url in enumerate(job_urls, 1):
        print(f"🔄 正在處理第 {i}/{len(job_urls)} 個職缺...")
        job_detail = fetch_job_vacancies_from_job_url(url)
        if job_detail:
            job_data.append(job_detail)
        time.sleep(0.5)  # 避免請求過於頻繁

    print(f"✅ 成功抓取 {len(job_data)} 筆職缺詳細資料")

    # 展平資料並儲存為CSV
    flattened_data = flatten_job_data(job_data)
    save_to_csv(flattened_data, 'job_vacancies.csv')

    print(f"📊 CSV檔案包含 {len(flattened_data)} 筆資料")


if __name__ == "__main__":
    main()
