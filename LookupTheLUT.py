# -*- coding: utf-8 -*-

import numpy as np
from scipy.spatial import KDTree
import time
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

def drawCTT(Pred, Obser):
    
    N = len(Pred)
    bias = np.mean(Pred - Obser)
    R2 = (np.sum((Pred-np.mean(Pred))*(Obser-np.mean(Obser)))/np.std(Pred)/np.std(Obser)/N)**2
    RMSE = (np.mean((Pred - Obser)**2))**0.5
    # NMAE = np.mean(np.abs(Pred - Obser))/(np.max(Obser)-np.min(Obser))*100
    Min = 0
    Max = 150
    
    plt.figure(figsize=(4,4))
    plt.hist2d(Obser, Pred, cmin = 0.50, bins=110,cmap = 'Spectral_r', 
               norm=LogNorm(),range=[(Min,Max), (Min,Max)])
    
    x = np.linspace(Min,Max,4)
    y = np.linspace(Min,Max,4)
    X = [Min,Max]
    Y = [Min,Max]
    plt.plot(X,Y,c='black',linewidth = 0.9, linestyle='--')
    plt.xticks(x,['0','50','100','150'])
    plt.yticks(y,['0','50','100','150'])
    # 在途中添加注释文本信息，前两个数代表文本在图中的像元空间xy坐标
    plt.text(3, 138, 'N=%d' % N, size=12)
    plt.text(3, 127, 'R²=%.2f' % R2, size=12)
    plt.text(3, 116, 'bias=%.2f' % bias, size=12)
    plt.text(3, 105, 'RMSE=%.2f' % RMSE, size=12, c='r')
    # 设置标题、x标签、y标签
    plt.ylabel('Estimated LWCRF (W/m2)', size=12)
    plt.xlabel('MODTRAN LWCRF (W/m2)', size=12)
    plt.colorbar(shrink=0.82)
    plt.axis('scaled')
    plt.savefig('F:/MyProject/LWCRF/temp.jpg', dpi=500, bbox_inches = 'tight')
    plt.show()

def Normalize(data,Weight):
    Max = np.max(data,axis=0)
    Min = np.min(data,axis=0)
    data = (data-Min)/(Max-Min)
    data = data*Weight
    return data,Max,Min

LUT = np.loadtxt('F:/MyProject/LWCRF/EstablishedLUT.txt')
LWCRF1 = LUT[:,-1]
LUT = LUT[:,[1,2,4,5]]  # DEM,CWV,CTT,COT
Weight = [5.25, 24.86, 33.55, 39.32]
LUT,Max,Min = Normalize(LUT,Weight)
tree = KDTree(LUT)


data = np.loadtxt('F:/MyProject/LWCRF/TIGR_LUT.txt')
LWCRF2 = data[:,-1]
pixels = data[:,:4]  # [3,4,6,7]
pixels = Weight*(pixels-Min)/(Max-Min)


t1 = time.time()
output=np.zeros(len(LWCRF2),)
for i,pixel in enumerate(pixels):
    distance, index = tree.query(pixel, k=10)   
    closest_record = LWCRF1[index]
    output[i] = np.mean(closest_record)
t2 = time.time()
print(np.round(t2-t1,2))

drawCTT(output, LWCRF2)

