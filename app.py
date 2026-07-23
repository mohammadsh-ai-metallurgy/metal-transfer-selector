# app.py - برنامه اصلی با منوی تعاملی
import sys
import os

# افزودن مسیر src به مسیرهای جستجوی پایتون
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data_loader import load_transfer_data, get_transfer_modes
from transfer_selector import TransferSelector

def display_header():
    """نمایش هدر برنامه"""
    print("\n" + "="*70)
    print("⚡ سیستم انتخاب حالت انتقال فلز در GMAW")
    print("   (Metal Transfer Mode Selector)")
    print("   بر اساس جریان، ولتاژ و نوع گاز محافظ")
    print("="*70)

def get_user_input():
    """گرفتن ورودی از کاربر"""
    print("\n📥 لطفاً اطلاعات زیر را وارد کنید:\n")
    
    print("【 پارامترهای جوشکاری 】")
    current = float(input("   جریان (A): "))
    voltage = float(input("   ولتاژ (V): "))
    
    print("\n【 نوع گاز محافظ (اختیاری) 】")
    print("   گزینه‌های پیشنهادی: CO2, Ar+CO2, Ar+O2, Ar")
    gas_type = input("   نوع گاز (یا Enter برای رد کردن): ").strip()
    if gas_type == "":
        gas_type = None
    
    print("\n【 قطر سیم (اختیاری) 】")
    wire_dia = input("   قطر سیم (mm) (یا Enter برای رد کردن): ").strip()
    if wire_dia == "":
        wire_dia = None
    else:
        wire_dia = float(wire_dia)
    
    return {
        'current': current,
        'voltage': voltage,
        'gas_type': gas_type,
        'wire_diameter': wire_dia
    }

def display_result(result, inputs):
    """نمایش نتایج"""
    print("\n" + "="*70)
    print("📊 نتیجه انتخاب حالت انتقال فلز:")
    print("="*70)
    
    print(f"\n🔧 پارامترهای ورودی:")
    print(f"   جریان: {inputs['current']} A")
    print(f"   ولتاژ: {inputs['voltage']} V")
    if inputs['gas_type']:
        print(f"   گاز محافظ: {inputs['gas_type']}")
    if inputs['wire_diameter']:
        print(f"   قطر سیم: {inputs['wire_diameter']} mm")
    
    if result['mode'] is None:
        print(f"\n❌ {result['message']}")
        print("💡 توصیه‌ها:")
        for rec in result['recommendations']:
            print(f"   {rec}")
        return
    
    print(f"\n✅ حالت تشخیص‌داده‌شده: {result['mode']}")
    print(f"📝 توضیحات: {result['description']}")
    print(f"📌 کاربرد: {result['application']}")
    print(f"💨 گاز محافظ مناسب: {result['suitable_gas']}")
    print(f"🔧 قطر سیم مناسب: {result['suitable_wire']} mm")
    
    print("\n💡 توصیه‌ها:")
    for rec in result['recommendations']:
        print(f"   {rec}")
    
    if result['warnings']:
        print("\n⚠️ هشدارها:")
        for warn in result['warnings']:
            print(f"   {warn}")
    
    print("\n" + "="*70)

def show_mode_ranges(selector):
    """نمایش محدوده پارامترهای هر حالت"""
    print("\n📋 محدوده پارامترهای حالت‌های انتقال:")
    print("-"*70)
    
    modes = get_transfer_modes()
    for mode in modes:
        range_data = selector.get_parameter_range(mode)
        if range_data:
            print(f"\n🔹 {mode}:")
            print(f"   جریان: {range_data['current_min']} - {range_data['current_max']} A")
            print(f"   ولتاژ: {range_data['voltage_min']} - {range_data['voltage_max']} V")
            print(f"   گاز: {range_data['suitable_gas']}")
            print(f"   کاربرد: {range_data['application']}")

def main():
    """برنامه اصلی"""
    
    display_header()
    
    # بارگذاری دیتابیس
    try:
        df = load_transfer_data()
        print(f"✅ دیتابیس با {len(df)} حالت انتقال بارگذاری شد!")
    except Exception as e:
        print(f"❌ خطا در بارگذاری دیتابیس: {e}")
        return
    
    # ایجاد شیء انتخاب‌کننده
    selector = TransferSelector()
    
    while True:
        print("\n" + "-"*70)
        print("📋 منوی اصلی:")
        print("  1. 🔍 تشخیص حالت انتقال")
        print("  2. 📋 مشاهده محدوده پارامترها")
        print("  3. 🚪 خروج")
        print("-"*70)
        
        choice = input("👉 انتخاب شما (1-3): ")
        
        if choice == '1':
            # دریافت ورودی
            inputs = get_user_input()
            
            print("\n🔄 در حال تشخیص حالت انتقال...")
            
            try:
                # تشخیص حالت
                result = selector.select_mode(
                    inputs['current'],
                    inputs['voltage'],
                    inputs['gas_type'],
                    inputs['wire_diameter']
                )
                
                # نمایش نتایج
                display_result(result, inputs)
                
            except Exception as e:
                print(f"❌ خطا در تشخیص: {e}")
            
        elif choice == '2':
            show_mode_ranges(selector)
            
        elif choice == '3':
            print("\n👋 خداحافظ! موفق باشید.")
            print("📌 پروژه شما در گیت‌هاب: metal-transfer-selector")
            break
        else:
            print("❌ انتخاب نامعتبر!")

if __name__ == "__main__":
    main()