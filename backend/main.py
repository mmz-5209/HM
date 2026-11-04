import matplotlib.pyplot as plt

# 原始数据
data = [12, 25, 18, 30, 22, 17, 28, 15]

# 计算统计值
avg = sum(data) / len(data)
max_val = max(data)
min_val = min(data)

print("原始数据：", data)
print(f"平均值：{avg:.2f}")
print(f"最大值：{max_val}")
print(f"最小值：{min_val}")

# 绘制柱状图
plt.bar(range(len(data)), data, color="#4488dd")
plt.axhline(y=avg, color="red", linestyle="--", label=f"均值={avg:.2f}")
plt.legend()
plt.title("数据统计可视化")
plt.show()
