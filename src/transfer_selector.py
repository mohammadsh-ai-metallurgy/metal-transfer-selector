# src/transfer_selector.py
from data_loader import load_transfer_data, get_transfer_by_parameters

class TransferSelector:
    """
    کلاس انتخاب حالت انتقال فلز در GMAW
    بر اساس محدوده جریان، ولتاژ و نوع گاز محافظ
    """
    
    def __init__(self):
        """بارگذاری دیتابیس در زمان ایجاد شیء"""
        self.df = load_transfer_data()
    
    def select_mode(self, current, voltage, gas_type=None, wire_diameter=None):
        """
        انتخاب بهترین حالت انتقال فلز بر اساس پارامترها
        
        ورودی:
            current: جریان (A)
            voltage: ولتاژ (V)
            gas_type: نوع گاز محافظ (اختیاری)
            wire_diameter: قطر سیم (اختیاری)
        
        خروجی:
            دیکشنری شامل حالت انتخاب‌شده و توصیه‌ها
        """
        # تشخیص حالت از دیتابیس
        result = get_transfer_by_parameters(current, voltage, gas_type)
        
        if result is None:
            return {
                'mode': None,
                'message': '⚠️ هیچ حالت انتقالی برای این پارامترها یافت نشد!',
                'recommendations': ['جریان یا ولتاژ را تغییر دهید.']
            }
        
        mode = result['حالت_انتقال']
        description = result['توضیحات']
        application = result['کاربرد']
        suitable_gas = result['گاز_محافظ_مناسب']
        suitable_wire = result['قطر_سیم_مناسب']
        
        # تولید توصیه‌ها
        recommendations = []
        warnings = []
        
        # توصیه بر اساس حالت
        if mode == 'Short Circuit':
            recommendations.append("✅ برای ورق‌های نازک (1-6mm) و جوشکاری در همه موقعیت‌ها مناسب است.")
            recommendations.append("💡 از گاز محافظ CO₂ یا Ar + CO₂ استفاده کنید.")
            if voltage > 22:
                warnings.append("⚠️ ولتاژ بالاتر از محدوده توصیه‌شده است. ممکن است به حالت Globular تغییر کند.")
        elif mode == 'Globular':
            recommendations.append("⚠️ حالت ناپایدار با spatter بالا. در صورت امکان از حالت دیگر استفاده کنید.")
            recommendations.append("💡 برای کاهش spatter، جریان را افزایش دهید یا از گاز Ar + CO₂ استفاده کنید.")
            if current > 250:
                recommendations.append("💡 با افزایش جریان، می‌توانید به حالت Spray برسید.")
        elif mode == 'Spray':
            recommendations.append("✅ بهترین حالت برای ورق‌های ضخیم (>6mm) با نفوذ بالا و spatter کم.")
            recommendations.append("💡 از گاز محافظ Ar + O₂ یا Ar + CO₂ (با CO₂ کم) استفاده کنید.")
            if current < 300:
                warnings.append("⚠️ جریان در مرز پایین محدوده Spray است. ممکن است ناپایداری رخ دهد.")
        elif mode == 'Pulsed Spray':
            recommendations.append("✅ کنترل حرارت ورودی عالی. مناسب برای همه ضخامت‌ها و موقعیت‌ها.")
            recommendations.append("💡 نیاز به منبع تغذیه پیشرفته با قابلیت Pulsed دارد.")
        
        # توصیه بر اساس قطر سیم
        if wire_diameter:
            if wire_diameter < 0.8 or wire_diameter > 1.6:
                warnings.append(f"⚠️ قطر سیم {wire_diameter}mm خارج از محدوده توصیه‌شده است.")
        
        return {
            'mode': mode,
            'description': description,
            'application': application,
            'suitable_gas': suitable_gas,
            'suitable_wire': suitable_wire,
            'recommendations': recommendations,
            'warnings': warnings
        }
    
    def get_parameter_range(self, mode_name):
        """
        دریافت محدوده پارامترها برای یک حالت خاص
        """
        row = self.df[self.df['حالت_انتقال'] == mode_name]
        if len(row) == 0:
            return None
        
        return {
            'current_min': row.iloc[0]['جریان_حداقل'],
            'current_max': row.iloc[0]['جریان_حداکثر'],
            'voltage_min': row.iloc[0]['ولتاژ_حداقل'],
            'voltage_max': row.iloc[0]['ولتاژ_حداکثر'],
            'suitable_gas': row.iloc[0]['گاز_محافظ_مناسب'],
            'application': row.iloc[0]['کاربرد']
        }

# تست سریع
if __name__ == "__main__":
    print("🧪 تست کلاس انتخاب حالت انتقال فلز...")
    
    selector = TransferSelector()
    
    # تست ۱: Short Circuit
    print("\n📊 تست ۱ - جریان 150A، ولتاژ 20V:")
    result = selector.select_mode(150, 20)
    if result['mode']:
        print(f"   ✅ حالت: {result['mode']}")
        print(f"   📝 توضیحات: {result['description']}")
        print(f"   📌 کاربرد: {result['application']}")
        print("   💡 توصیه‌ها:")
        for rec in result['recommendations']:
            print(f"      {rec}")
        if result['warnings']:
            print("   ⚠️ هشدارها:")
            for warn in result['warnings']:
                print(f"      {warn}")
    
    # تست ۲: Spray
    print("\n📊 تست ۲ - جریان 350A، ولتاژ 30V:")
    result = selector.select_mode(350, 30)
    if result['mode']:
        print(f"   ✅ حالت: {result['mode']}")
        print(f"   📝 توضیحات: {result['description']}")
        print(f"   📌 کاربرد: {result['application']}")
        print("   💡 توصیه‌ها:")
        for rec in result['recommendations']:
            print(f"      {rec}")
        if result['warnings']:
            print("   ⚠️ هشدارها:")
            for warn in result['warnings']:
                print(f"      {warn}")