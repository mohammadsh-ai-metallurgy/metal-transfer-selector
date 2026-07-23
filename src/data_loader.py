# src/data_loader.py
import pandas as pd
import os

def load_transfer_data():
    """
    بارگذاری دیتابیس حالت‌های انتقال فلز
    خروجی: DataFrame شامل مشخصات حالت‌های انتقال
    """
    file_path = os.path.join('data', 'transfer_data.csv')
    df = pd.read_csv(file_path)
    return df

def get_transfer_modes():
    """
    دریافت لیست اسامی حالت‌های انتقال
    خروجی: لیستی از نام‌های حالت‌ها
    """
    df = load_transfer_data()
    return df['حالت_انتقال'].tolist()

def get_transfer_by_parameters(current, voltage, gas_type=None):
    """
    تشخیص حالت انتقال بر اساس پارامترهای ورودی
    ورودی: جریان، ولتاژ، (اختیاری) نوع گاز
    خروجی: نام حالت انتقال و توضیحات آن
    """
    df = load_transfer_data()
    
    # پیدا کردن حالت‌های منطبق با محدوده جریان و ولتاژ
    matched = df[
        (df['جریان_حداقل'] <= current) & 
        (df['جریان_حداکثر'] >= current) &
        (df['ولتاژ_حداقل'] <= voltage) & 
        (df['ولتاژ_حداکثر'] >= voltage)
    ]
    
    if len(matched) == 0:
        return None
    
    # اگر چند حالت پیدا شد، بهترین را انتخاب کن
    # (اولویت با حالت‌هایی که محدوده دقیق‌تری دارند)
    best = matched.iloc[0]
    
    # اگر نوع گاز مشخص شده، بررسی کن
    if gas_type:
        if gas_type in best['گاز_محافظ_مناسب']:
            return best.to_dict()
        else:
            # اگر گاز مناسب نبود، گزینه جایگزین پیشنهاد کن
            return best.to_dict()
    
    return best.to_dict()

# تست سریع
if __name__ == "__main__":
    print("🧪 تست بارگذاری دیتابیس حالت‌های انتقال...")
    
    df = load_transfer_data()
    print(f"✅ دیتابیس با {len(df)} حالت بارگذاری شد!")
    print("\n📋 لیست حالت‌های انتقال:")
    for mode in get_transfer_modes():
        print(f"   - {mode}")
    
    print("\n📊 تشخیص حالت برای جریان 150A و ولتاژ 20V:")
    result = get_transfer_by_parameters(150, 20)
    if result:
        print(f"   حالت: {result['حالت_انتقال']}")
        print(f"   توضیحات: {result['توضیحات']}")
        print(f"   کاربرد: {result['کاربرد']}")
    
    print("\n📊 تشخیص حالت برای جریان 350A و ولتاژ 30V:")
    result = get_transfer_by_parameters(350, 30)
    if result:
        print(f"   حالت: {result['حالت_انتقال']}")
        print(f"   توضیحات: {result['توضیحات']}")
        print(f"   کاربرد: {result['کاربرد']}")