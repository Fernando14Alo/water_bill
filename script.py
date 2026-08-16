import json

class floor:
    # id: 层数, num: 水表读数
    def __init__(self, id, num):
        self.id = id
        self.num = num
        self.grad = []
        self.bill = 0
    
    def __lt__(self, other):
        return self.num < other.num
    
    # 计算水费
    def getBill(self, bills):
        self.bill = 0
        
        for i in range(len(self.grad) + 1):
            # 最大梯度
            if i == len(self.grad):
                self.bill += bills[i] * self.num
                break
            # 已满梯度
            elif self.num <= self.grad[i]:
                self.bill += bills[i] * self.num
                self.grad[i] -= self.num
                break
            # 未满梯度
            self.bill += bills[i] * self.grad[i]
            self.num -= self.grad[i]
            self.grad[i] = 0

def cal(subs, bills):
    subs.sort()
    
    for i in range(len(subs)):
        # 计算当前楼层的水费
        subs[i].getBill(bills)
        
        # 如果当前楼层的梯度小于上一个楼层的梯度，则将未用的梯度额度平均分配给后续楼层
        for j in range(i + 1, len(subs)):
            cnt = len(subs) - i - 1
            for k in range(len(subs[j].grad)):
                subs[j].grad[k] += subs[i].grad[k] / cnt
        
    return subs
        

if __name__ == '__main__':
    # 分表读数 梯度端点 梯度水费 总表水费
    subs, grads, bills, total = [], [], [], 0

    # 读取配置文件中的数据
    with open('conf.json', 'r', encoding='utf-8') as f:
        conf = json.load(f)
    
    for key, value in conf.items():
        if key.startswith('sub'):
            subs.append(floor(int(key[-1]), value))
        elif key.startswith('grad'):
            grads.append(float(value) / len(subs))
        elif key.startswith('bill'):
            bills.append(float(value))
        elif key == 'total':
            total = round(float(value), 2)

    for i in range(1, len(grads)):
        grads[i] -= grads[i-1]

    for sub in subs:
        sub.grad = grads.copy()

    # 计算水费
    subs = cal(subs, bills)
    
    # 误差计算
    offset = total
    for sub in subs:
        offset -= sub.bill
    
    for i in range(len(subs) - 1):
        subs[i].bill += offset / len(subs)
        subs[i].bill = round(subs[i].bill, 2)
        total -= subs[i].bill
    subs[-1].bill = total

    # 输出结果
    for sub in subs:
        print(f'第{sub.id}层水费: {sub.bill}')