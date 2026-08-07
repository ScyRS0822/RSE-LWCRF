# -*- coding: utf-8 -*-

import os
import re
import pandas as pd
import numpy as np
import subprocess
import random

# The 2311 TIGR atmospheric profiles are available at https://ara.lmd.polytechnique.fr/index.php?page=tigr

def ClearTAPE5(dem,cwv,aero,TIGR,Layers):
    
    dem = str('%.3f' % dem)
    cwv = str('%.6f' % cwv)
    aero = str(aero)
    Layers = str(Layers)
    
    tape5 = 'MMF 9    3    1    1    0    0    0    6    6    6    1    1    0   0.000    -52\n' +\
    'TFF  8   0   400.000g '+cwv+'  0.0000000F F F F F               0.000     0.000     0.000     0.000         0\n' +\
    '    '+aero+'    0    1    0    0    0     0.000     0.000     0.000     0.000     '+dem+'\n' +\
    '   '+Layers+'    0    0Radiosonde Data           6370    0         0         0\n' +\
    TIGR +\
    '100.000000  0.000000180.000000   0.00000  0.000000  0.000000    0       0.000000  0.000000\n' +\
    ' 100.000002500.00000 10000.000   1.00000 W                 0     0.000\n' +\
    '    0\n'
    
    return tape5


def CloudyTAPE5(profile,dem,cwv,cbh,cot,aero,cloud,TIGR,Layers,CEC):
    
    DEM = str('%.3f' % dem)
    CWV = str('%.6f' % cwv)
    cgt = cot/CEC
    CGT = str('%.6f' % cgt)
    aero = str(aero)
    cloud = str(cloud)
    Layers = str(Layers)
    
    if cbh<10:
        CBH1 = str('%.6f' % cbh)
    else:
        CBH1 = str('%.5f' % cbh)
        
    if CEC < 100:
        CEC = format(CEC, '8.5f')
    else:
        CEC = format(CEC, '8.4f')
    
    CBH = dem+cbh   # 这里高度是以地表为起算点，用来查大气廓线里云的温度。
    CTH = dem+cbh+cgt
    
    CBT = (np.ceil(CBH)-CBH)*profile['T'][np.floor(CBH)] + (CBH - np.floor(CBH))*profile['T'][np.ceil(CBH)]
    CTT = (np.ceil(CTH)-CTH)*profile['T'][np.floor(CTH)] + (CTH - np.floor(CTH))*profile['T'][np.ceil(CTH)]
    
    if CTT > 273.15:
        
        H1 = str('%10.6f' % CBH)
        H2 = str('%10.6f' % (CBH + cgt/3))
        H3 = str('%10.6f' % (CBH + 2*cgt/3))
        H4 = str('%10.6f' % (CBH + cgt))
        
        tape5 = 'MMF 9    3    1    1    0    0    0    6    6    6    1    1    0   0.000    -52\n' +\
                'TFF 8    0   400.000g '+CWV+'  0.0000000F F F F F          F    0.000     0.000     0.000     0.000         0\n' +\
                '    '+aero+'    0    1    0    '+cloud+'    0     0.000     0.000     0.000     0.000     '+DEM+'\n' +\
                CGT+CBH1+CEC+'   4   0 0.65000-9.00000-9.00000-9.00000-9.00000-9.00000\n' +\
                '   '+Layers+'    0    0Radiosonde Data           6370    0         0         0\n' +\
                TIGR +\
                H1+'  0.200000  0.000000  0.000000\n' +\
                H2+'  0.580000  0.000000  0.000000\n' +\
                H3+'  0.400000  0.000000  0.000000\n' +\
                H4+'  0.000000  0.000000  0.000000\n' +\
                '100.000000  0.000000180.000000   0.00000  0.000000  0.000000    0       0.000000  0.000000\n' +\
                '2500.00000 100.00000 100.00000   1.00000 W                 0     0.000\n' +\
                '    0\n'
    
    elif CBT < 273.15:
        
        H1 = str('%10.6f' % CBH)
        H2 = str('%10.6f' % (CBH + cgt/3))
        H3 = str('%10.6f' % (CBH + 2*cgt/3))
        H4 = str('%10.6f' % (CBH + cgt))
        
        tape5 = 'MMF 9    3    1    1    0    0    0    6    6    6    1    1    0   0.000    -52\n' +\
                'TFF 8    0   400.000g '+CWV+'  0.0000000F F F F F          F    0.000     0.000     0.000     0.000         0\n' +\
                '    '+aero+'    0    1    0    '+cloud+'    0     0.000     0.000     0.000     0.000     '+DEM+'\n' +\
                CGT+CBH1+CEC+'   4   0 0.65000-9.00000-9.00000-9.00000-9.00000-9.00000\n' +\
                '   '+Layers+'    0    0Radiosonde Data           6370    0         0         0\n' +\
                TIGR +\
                H1+'  0.000000  0.002000  0.000000\n' +\
                H2+'  0.000000  0.008000  0.000000\n' +\
                H3+'  0.000000  0.004000  0.000000\n' +\
                H4+'  0.000000  0.000000  0.000000\n' +\
                '100.000000  0.000000180.000000   0.00000  0.000000  0.000000    0       0.000000  0.000000\n' +\
                '2500.00000 100.00000 100.00000   1.00000 W                 0     0.000\n' +\
                '    0\n'
        
    else:
        Height0 = (273.15-CBT)*(CTH-CBH)/(CTT-CBT) + CBH   # 指273.15K所在高度
        WaterThickness = Height0 - CBH
        IceThickness = CTH - Height0
        
        H1 = str('%10.6f' % CBH)
        H2 = str('%10.6f' % (CBH + WaterThickness/1.5))
        
        H3 = str('%10.6f' % (Height0 + IceThickness/3))
        H4 = str('%10.6f' % (Height0 + IceThickness/1.5))
        H5 = str('%10.6f' % CTH)
        
        tape5 = 'MMF 9    3    1    1    0    0    0    6    6    6    1    1    0   0.000    -52\n' +\
                'TFF 8    0   400.000g '+CWV+'  0.0000000F F F F F          F    0.000     0.000     0.000     0.000         0\n' +\
                '    '+aero+'    0    1    0    '+cloud+'    0     0.000     0.000     0.000     0.000     '+DEM+'\n' +\
                CGT+CBH1+CEC+'   5   0 0.65000-9.00000-9.00000-9.00000-9.00000-9.00000\n' +\
                '   '+Layers+'    0    0Radiosonde Data           6370    0         0         0\n' +\
                TIGR +\
                H1+'  0.200000  0.000000  0.000000\n' +\
                H2+'  0.580000  0.000000  0.000000\n' +\
                H3+'  0.000000  0.008000  0.000000\n' +\
                H4+'  0.000000  0.003000  0.000000\n' +\
                H5+'  0.000000  0.000000  0.000000\n' +\
                '100.000000  0.000000180.000000   0.00000  0.000000  0.000000    0       0.000000  0.000000\n' +\
                '2500.00000 100.00000 100.00000   1.00000 W                 0     0.000\n' +\
                '    0\n'
    return tape5



LUT,L = np.zeros((20000,12)),0

TIGR_list = [7,51,220,307,412,621,749,965,1026,1104,1325,1497,1552,1606,1737,1897,1999,2024,2151,2249,2302]
TIGR_list = [122,363,817,1175,1389,1488,1777,1881,2288]
dem_list = [5.492, 4.637, 3.769, 2.885, 2.053, 1.542, 1.035, 0.517, 0.000]
cwv_list = [0.09, 0.18, 0.35, 0.65, 1.1, 1.7, 1.9, 2.6, 3.3, 4.2, 5.1]
cbh_list = [0.5, 0.9, 1.5, 1.9, 2.5, 3.5, 4.5, 5.5, 7.6, 8.9, 11]
aero_list = [1, 2, 5]
cot_list = [0.35, 0.95, 1.3, 1.7, 2.5, 2.9, 3.5, 6, 9, 15, 25, 50, 70, 140]
cloud_list = [1, 2, 3, 4, 5, 6, 7, 8, 9]
cec_list = [30,60,90,120]



Combinations = []
for _ in range(20000):  # 生成20000个随机组合
    random_combination = (
        random.choice(TIGR_list),
        random.choice(dem_list),
        random.choice(cwv_list),
        random.choice(cbh_list),
        random.choice(aero_list),
        random.choice(cot_list),
        random.choice(cloud_list),
        random.choice(cec_list)
    )
    Combinations.append(random_combination)



for i,combination in enumerate(Combinations):
    
    if i%1000 ==0:
        np.savetxt('F:/MyProject/LWCRF/TIGR_LUT1.txt', LUT[:L], fmt='%10.2f', delimiter='\t')
        print(i,'  ',L)
    
    DEM,CWV,CBH = combination[1],combination[2],combination[3]
    AERO,COT,CLOUD,CEC = combination[4],combination[5],combination[6],combination[7]
    
    TIGRpath = 'H:/TIGR/ClearTIGR2/TIGR'+str(combination[0]).zfill(4)+'.dat'
    with open(TIGRpath, "r", encoding="utf-8") as file:
        TIGR = file.readlines()
    
    # 去掉低于DEM的底层廓线
    filtered_lines = []
    for line in TIGR:
        # 去掉行首尾的空白字符并分割
        parts = line.strip().split()
        # 检查第一列（海拔）是否大于等于DEM
        if float(parts[0]) >= DEM:
            filtered_lines.append(line)
    
    TIGR = ''.join(filtered_lines)
    Layers = TIGR.count('\n')
    
    tape5 = ClearTAPE5(DEM, CWV, AERO, TIGR, Layers)
    
    with open(r"D:\Modtran5\bin\tape5", 'w', encoding='ascii') as file:
        file.write(tape5)
    os.chdir(r'D:\Modtran5\bin')
    exe_path = 'Mod5.2.1.0.exe'
    stats = subprocess.check_call([exe_path])
    
    # 读取tape6
    with open('tape6', 'r', encoding='ISO-8859-1') as file:
        content = file.read()
        
    Warning1 = 'The water column is being set to the minimum'.upper()
    Warning2 = 'The water column is being set to the maximum'.upper()
    
    if Warning1 in content:  # 水汽太少，无法支持大气生成这么厚的云
        # print('Warning 1')
        continue
    if Warning2 in content:  # 海拔过高或水汽过饱和，大气无法装得下这么多水汽
        # print('Warning 2')
        continue
    
    # 查找LWDRclr
    matches = re.finditer(re.escape('INTEGRATED COOLING RATES AND VERTICAL FLUXES FROM'), content)
    for match in matches:
        line = content[:match.start()].count('\n') + 5
        lines = content.split('\n')
        strLWDR = lines[line]
        strLWDR = strLWDR.split()
        LWDRclr = float(strLWDR[-1])
    # print(LWDRclr)
    
    profile = pd.read_csv(TIGRpath, sep='\s+', header=None, names=['H', 'P', 'T','H20','CO2','O3'])
    
    tape5 = CloudyTAPE5(profile, DEM, CWV, CBH, COT, AERO, CLOUD, TIGR, Layers, CEC)
    
    with open(r"D:\Modtran5\bin\tape5", 'w', encoding='ascii') as file:
        file.write(tape5)
    os.chdir(r'D:\Modtran5\bin')
    exe_path = 'Mod5.2.1.0.exe'
    stats = subprocess.check_call([exe_path])
    
    # 读取tape6
    with open('tape6', 'r', encoding='ISO-8859-1') as file:
        content = file.read()
    
    if Warning1 in content:  # 水汽太少，无法支持大气生成这么厚的云
        # print('Warning 1')
        continue
    if Warning2 in content:  # 海拔过高或水汽过饱和，大气无法装得下这么多水汽
        # print('Warning 2')
        continue
    
    # 查找LWDRcld
    matches = re.finditer(re.escape('INTEGRATED COOLING RATES AND VERTICAL FLUXES FROM'), content)
    for match in matches:
        line = content[:match.start()].count('\n') + 5
        lines = content.split('\n')
        strLWDR = lines[line]
        strLWDR = strLWDR.split()
        LWDRcld = float(strLWDR[-1])
    
    # 查找CTT
    CGT = COT/CEC
    matches = re.finditer(re.escape('CNTMSLF   CNTMFRN MOL SCAT     N-1     O'), content)
    for match in matches:
        line0 = content[:match.start()].count('\n') + 2
        for line in range(line0,line0+50):
            strLWDR = lines[line]
            strLWDR = strLWDR.split()
            if np.round(DEM+CBH+CGT,3) == np.round(float(strLWDR[1]),3):
                break
        CTT = float(strLWDR[3])
    
    LWCRF = LWDRcld - LWDRclr
    
    LUT[L] = [DEM,CWV,CTT,COT,combination[0],CBH,AERO,CLOUD,CEC,LWDRclr,LWDRcld,LWCRF]
    L = L+1
    # print(LWCRF)

np.savetxt('F:/MyProject/LWCRF/TIGR_LUT.txt', LUT[:L], fmt='%10.2f', delimiter='\t')








