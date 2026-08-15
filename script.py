import json

class floor:
    # id: 层数, num: 水表读数
    def __init__(self, id, num):
        self.id = id
        self.num = num
        self.grad = 0
    
    def __lt__(self, other):
        return self.num < other.num
    
    # 计算当前楼层的梯度和未用梯度额度
    def getGrad(self, lastGrad, grads):
        for i in range(len(grads)):
            if self.num <= grads[i]:
                self.grad = i
                return (grads[i] - self.num) if i > lastGrad else 0
        
        return 0
    
    # 计算水费
    def bill(self, bills, grads):
        sum = 0
        
        for i in range(len(grads) + 1):
            if i == len(grads) or self.num <= grads[i]:
                sum += bills[i] * (self.num - (grads[i-1] if i > 0 else 0))
                break
            sum += bills[i] * (grads[i] - (grads[i-1] if i > 0 else 0))
        
        return sum

def cal(subs, grads, bills):
    gradOffset = 0
    
    subs.sort()
    
    for i in range(len(subs)):
        # 计算当前楼层的水费
        bill = subs[i].bill(bills, grads)

        # 未用梯度额度
        gradOffset = subs[i].getGrad(subs[i-1].grad if i > 0 else -1, grads)
        
        # 如果当前楼层的梯度小于上一个楼层的梯度，则将未用的梯度额度平均分配给后续楼层
        if i > 0 and subs[i-1].grad < subs[i].grad:
            for j in range(subs[i].grad, len(grads)):
                grads[j] += gradOffset / (len(subs) - 1 - i)
        
        yield subs[i].id, bill
        

if __name__ == '__main__':
    # 分表读数 总表读数 梯度端点 梯度水费
    subs, total, grads, bills = [], 0, [], []

    # 读取配置文件中的数据
    with open('conf.json', 'r', encoding='utf-8') as f:
        conf = json.load(f)
    
    for key, value in conf.items():
        if key.startswith('sub'):
            subs.append(floor(int(key[-1]), value))
        elif key == 'total':
            total = value
        elif key.startswith('grad') and not key.endswith('bill'):
            grads.append(float(value) / len(subs))
        elif key.startswith('grad') and key.endswith('bill'):
            bills.append(value)

    for sub, bill in cal(subs, grads, bills):
        print(f'第{sub}户水费: {bill}元')
