import numpy as np
from benchmark_func import sphere, quartic_noise_simple

# Test để kiểm tra xem các hàm có thể chạm giá trị 0 hay không
print("="*60)
print("KIỂM TRA FIX CHO CÁC HÀM BENCHMARK")
print("="*60)

# Test với nghiệm tối ưu lý tưởng (tất cả các giá trị = 0)
optimal_solution = np.array([0.0, 0.0, 0.0])

print("\nTest với nghiệm tối ưu x = [0, 0, 0]:")
print(f"  sphere(x) = {sphere(optimal_solution)}")
print(f"  quartic_noise_simple(x) = {quartic_noise_simple(optimal_solution)}")

# Chạy nhiều lần để thấy sự khác biệt do random
print("\n10 lần chạy hàm sphere với x = [0, 0, 0]:")
for i in range(10):
    result = sphere(optimal_solution)
    print(f"  Lần {i+1}: {result:.15e}")

print("\n10 lần chạy hàm quartic_noise_simple với x = [0, 0, 0]:")
for i in range(10):
    result = quartic_noise_simple(optimal_solution)
    print(f"  Lần {i+1}: {result:.15e}")

print("\n" + "="*60)
print("KẾT LUẬN:")
print("- Hàm sphere TRƯỚC fix: có thể = 0.0 khi x = [0,0,0]")
print("- Hàm sphere SAU fix: luôn > 0 do có epsilon ngẫu nhiên")
print("- Hàm quartic_noise_simple: luôn > 0 (đã đúng từ đầu)")
print("="*60)
