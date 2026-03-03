import pandas as pd
import numpy as np
import re

def analyze_csv():
    # 讀取CSV檔案
    df = pd.read_csv('避難收容處所點位檔案v9.csv')
    
    print("=== CSV檔案分析報告 ===")
    print(f"總資料筆數: {len(df)}")
    print(f"總欄位數: {len(df.columns)}")
    print(f"欄位名稱: {list(df.columns)}")
    print("\n")
    
    # 1. 檢查缺失值
    print("=== 1. 缺失值分析 ===")
    missing_data = df.isnull().sum()
    for col, missing_count in missing_data.items():
        if missing_count > 0:
            missing_percentage = (missing_count / len(df)) * 100
            print(f"- {col}: {missing_count} 筆缺失 ({missing_percentage:.1f}%)")
    
    # 2. 檢查資料類型
    print("\n=== 2. 資料類型分析 ===")
    for col in df.columns:
        print(f"- {col}: {df[col].dtype}")
    
    # 3. 檢查經緯度異常值
    print("\n=== 3. 經緯度異常值分析 ===")
    # 經度範圍檢查 (台灣經度約在 119-122 之間)
    invalid_long = df[(df['經度'] < 119) | (df['經度'] > 122)]
    if len(invalid_long) > 0:
        print(f"- 經度異常: {len(invalid_long)} 筆")
    
    # 緯度範圍檢查 (台灣緯度約在 21-26 之間)
    invalid_lat = df[(df['緯度'] < 21) | (df['緯度'] > 26)]
    if len(invalid_lat) > 0:
        print(f"- 緯度異常: {len(invalid_lat)} 筆")
    
    # 4. 檢查電話格式
    print("\n=== 4. 電話格式分析 ===")
    phone_patterns = {
        '標準格式': r'^\d{2,4}-\d{6,8}$',
        '含分機': r'^\d{2,4}-\d{6,8}#\d+$',
        '特殊符號': r'^\d{2,4}-\d{6,8}[*]\d+$',
        '純數字': r'^\d{7,10}$'
    }
    
    phone_issues = []
    for idx, phone in df['管理人電話'].items():
        if pd.isna(phone):
            continue
        phone_str = str(phone).strip()
        valid_format = False
        for pattern_name, pattern in phone_patterns.items():
            if re.match(pattern, phone_str):
                valid_format = True
                break
        if not valid_format:
            phone_issues.append((idx, phone_str))
    
    print(f"- 電話格式異常: {len(phone_issues)} 筆")
    for idx, phone in phone_issues[:5]:  # 只顯示前5筆
        print(f"  第{idx+1}行: {phone}")
    
    # 5. 檢查預計收容人數
    print("\n=== 5. 預計收容人數分析 ===")
    df['預計收容人數'] = pd.to_numeric(df['預計收容人數'], errors='coerce')
    negative_capacity = df[df['預計收容人數'] < 0]
    zero_capacity = df[df['預計收容人數'] == 0]
    
    print(f"- 負數收容人數: {len(negative_capacity)} 筆")
    print(f"- 零收容人數: {len(zero_capacity)} 筆")
    
    # 6. 檢查村里欄位特殊字符
    print("\n=== 6. 村里欄位特殊字符分析 ===")
    special_chars = []
    for idx, village in df['村里'].items():
        if pd.isna(village):
            continue
        if '?' in str(village):
            special_chars.append((idx, village))
    
    print(f"- 包含問號的村里: {len(special_chars)} 筆")
    for idx, village in special_chars:
        print(f"  第{idx+1}行: {village}")
    
    # 7. 檢查適用災害類別格式
    print("\n=== 7. 適用災害類別格式分析 ===")
    disaster_types = df['適用災害類別'].dropna()
    unique_formats = set()
    for disaster in disaster_types:
        if isinstance(disaster, str):
            # 檢查分隔符號
            if ',' in disaster:
                unique_formats.add('逗號分隔')
            elif '、' in disaster:
                unique_formats.add('頓號分隔')
            else:
                unique_formats.add('單一災害')
    
    print(f"- 災害類別格式: {list(unique_formats)}")
    
    # 8. 檢查重複資料
    print("\n=== 8. 重複資料分析 ===")
    duplicates = df.duplicated()
    print(f"- 完全重複資料: {duplicates.sum()} 筆")
    
    # 檢查地址重複
    address_duplicates = df.duplicated(subset=['避難收容處所地址'])
    print(f"- 地址重複資料: {address_duplicates.sum()} 筆")
    
    return df, {
        'missing_data': missing_data,
        'phone_issues': phone_issues,
        'special_chars': special_chars,
        'invalid_long': invalid_long,
        'invalid_lat': invalid_lat,
        'negative_capacity': negative_capacity,
        'zero_capacity': zero_capacity
    }

if __name__ == "__main__":
    df, issues = analyze_csv()
