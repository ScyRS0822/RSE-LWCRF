# -*- coding: utf-8 -*-

import os
import re
import pandas as pd
import numpy as np
import subprocess
import matplotlib.pyplot as plt

# define the clear-sky conditions in the MODTRAN TAPE5 file
def ClearTAPE5(amt,dem,cwv):
    
    AMT = str(amt)
    DEM = str('%.3f' % dem)
    CWV = str('%.6f' % cwv)
    
    tape5 = 'MMF '+AMT+'    3    1    1    0    0    0    0    0    0    0    0    0   0.000    -52\n' +\
    'TFF 8    0   400.000g '+CWV+'  0.0000000F F F F F          F    0.000     0.000     0.000     0.000         0\n' +\
    '    2    0    1    0    0    0    12.000     0.000     0.000     0.000     '+DEM+'\n' +\
    '100.000000  0.000000180.000000   0.00000  0.000000  0.000000    0       0.000000  0.000000\n' +\
    '2500.00000 100.00000 100.00000   1.00000 W                 0     0.000\n' +\
    '    0\n'
    return tape5


# define the cloudy-sky conditions in the MODTRAN TAPE5 file
def CloudyTAPE5(profile,amt,dem,cwv,cbh,cot):
    
    AMT = str(amt)
    DEM = str('%.3f' % dem)
    CWV = str('%.6f' % cwv)
    cgt = cot/50
    CGT = str('%.6f' % cgt)
    
    if cbh<10:
        CBH1 = str('%.6f' % cbh)
    else:
        CBH1 = str('%.5f' % cbh)
    
    CBH = dem+cbh   # 这里高度是以地表为起算点，用来查大气廓线里云的温度。
    CTH = dem+cbh+cgt
    
    CBT = (np.ceil(CBH)-CBH)*profile['Temperature'][np.floor(CBH)] + (CBH - np.floor(CBH))*profile['Temperature'][np.ceil(CBH)]
    CTT = (np.ceil(CTH)-CTH)*profile['Temperature'][np.floor(CTH)] + (CTH - np.floor(CTH))*profile['Temperature'][np.ceil(CTH)]
    
    if CTT > 273.15:
        
        H1 = str('%10.6f' % CBH)
        H2 = str('%10.6f' % (CBH + cgt/3))
        H3 = str('%10.6f' % (CBH + 2*cgt/3))
        H4 = str('%10.6f' % (CBH + cgt))
        
        tape5 = 'MMF '+AMT+'    3    1    1    0    0    0    0    0    0    0    0    0   0.000    -52\n' +\
                'TFF 8    0   400.000g '+CWV+'  0.0000000F F F F F          F    0.000     0.000     0.000     0.000         0\n' +\
                '    2    0    1    0    1    0    12.000     0.000     0.000     0.000     '+DEM+'\n' +\
                CGT+CBH1+'50.00000   4   0 0.65000-9.00000-9.00000-9.00000-9.00000-9.00000\n' +\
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
        
        tape5 = 'MMF '+AMT+'    3    1    1    0    0    0    0    0    0    0    0    0   0.000    -52\n' +\
                'TFF 8    0   400.000g '+CWV+'  0.0000000F F F F F          F    0.000     0.000     0.000     0.000         0\n' +\
                '    2    0    1    0    1    0    12.000     0.000     0.000     0.000     '+DEM+'\n' +\
                CGT+CBH1+'50.00000   4   0 0.65000-9.00000-9.00000-9.00000-9.00000-9.00000\n' +\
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
        
        tape5 = 'MMF '+AMT+'    3    1    1    0    0    0    0    0    0    0    0    0   0.000    -52\n' +\
                'TFF 8    0   400.000g '+CWV+'  0.0000000F F F F F          F    0.000     0.000     0.000     0.000         0\n' +\
                '    2    0    1    0    1    0    12.000     0.000     0.000     0.000     '+DEM+'\n' +\
                CGT+CBH1+'50.00000   5   0 0.65000-9.00000-9.00000-9.00000-9.00000-9.00000\n' +\
                H1+'  0.200000  0.000000  0.000000\n' +\
                H2+'  0.580000  0.000000  0.000000\n' +\
                H3+'  0.000000  0.008000  0.000000\n' +\
                H4+'  0.000000  0.003000  0.000000\n' +\
                H5+'  0.000000  0.000000  0.000000\n' +\
                '100.000000  0.000000180.000000   0.00000  0.000000  0.000000    0       0.000000  0.000000\n' +\
                '2500.00000 100.00000 100.00000   1.00000 W                 0     0.000\n' +\
                '    0\n'
    return tape5




# run MODTRAN6.0 for each parameter group and save the outputs as a LUT file
ii = 0
LUT = np.zeros((1000000,9))
os.chdir('C:/PcModWin6/bin')

for a,amt in enumerate([1,2,3,4,5]):
    
    if amt<3.5:
        continue
    
    Profiles = ['Tropical.dat','MidLat_Summer.dat','MidLat_Winter.dat','SubArc_Summer.dat','SubArc_Winter.dat']
    profile = pd.read_csv('C:/PcModWin6/bin/Profile/'+Profiles[a], sep='\s+', skiprows=4, 
                          header=None,usecols=[1, 3], names=['Altitude', 'Temperature'])
    
    for b,dem in enumerate([0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5, 5.5]):
        
        print(amt,'  ',dem)
        
        for c,cwv in enumerate([0.05, 0.07, 0.10, 0.13, 0.16, 0.20, 0.25, 0.31, 0.4, 0.5, 0.6, 0.7, 
                                0.85, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.25, 2.5, 2.75, 3, 3.4, 4, 4.8, 6]):

            # 特定大气廓线所能容纳的CWV最大值
            if amt=='2' and cwv>5.34:
                break
            if amt=='3' and cwv>1.37:
                break
            if amt=='4' and cwv>3.12:
                break
            if amt=='5' and cwv>0.62:
                break
            
            tape5 = ClearTAPE5(amt,dem,cwv)
        
            with open('C:/PcModWin6/bin/new.tp5', 'w', encoding='ascii') as file:
                file.write(tape5)
            
            # 调用MODTRAN6
            exe_path = 'modwin6pnc.exe'
            stats = subprocess.check_call([exe_path])

            # 读取tape6
            with open('new.tp6', 'r', encoding='ascii') as file:
                content = file.read()
                
            if 'The water column is being set to the minimum' in content:
                print('Warning 1')
            
            if 'The water column is being set to the maximum' in content:
                # DEM设置得太高，对流层变薄，无法装下本来允许的CWV最大值
                break
            
            # 查找LWDRclr
            matches = re.finditer(re.escape('INTEGRATED COOLING RATES AND VERTICAL FLUXES FROM'), content)
            for match in matches:
                line = content[:match.start()].count('\n') + 5
                lines = content.split('\n')
                strLWDR = lines[line]
                strLWDR = strLWDR.split()
                LWDRclr = float(strLWDR[-1])
            
            for d,cbh in enumerate([0.2, 0.3, 0.4, 0.6, 0.8, 1.0, 1.3, 1.6, 1.9, 2.2, 2.5, 
                                    3.0, 3.5, 4.0, 4.5, 5.0, 6, 7, 8, 9, 10, 12]):
                for e,cot in enumerate([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.4, 1.6, 1.8, 2.0, 2.3, 2.6, 3.0, 4, 5, 7, 10, 30, 99]):
                    
                    # 云几何厚度。云消光系数取固定值50。
                    cgt = cot/50

                    tape5 = CloudyTAPE5(profile,amt,dem,cwv,cbh,cot)
                    
                    with open('C:/PcModWin6/bin/new.tp5', 'w', encoding='ascii') as file:
                        file.write(tape5)
                    
                    exe_path = 'modwin6pnc.exe'
                    stats = subprocess.check_call([exe_path])
                    
                    with open('new.tp6', 'r', encoding='ascii') as file:
                        content = file.read()
                    
                    if 'The water column is being set to the minimum' in content:  # 水汽太少，无法支持大气生成这么厚的云
                        break
                    if 'The water column is being set to the maximum' in content:
                        print('Warning 2')
                    
                    # 查找LWDRcld
                    matches = re.finditer(re.escape('INTEGRATED COOLING RATES AND VERTICAL FLUXES FROM'), content)
                    for match in matches:
                        line = content[:match.start()].count('\n') + 5
                        lines = content.split('\n')
                        strLWDR = lines[line]
                        strLWDR = strLWDR.split()
                        LWDRcld = float(strLWDR[-1])
                    
                    # 查找CTT
                    matches = re.finditer(re.escape('N2_296Kcntm H2O_SlfCntm H2O_AirCntm   MOL_SCAT'), content)
                    for match in matches:
                        line0 = content[:match.start()].count('\n') + 2
                        for line in range(line0,line0+50):
                            strLWDR = lines[line]
                            strLWDR = strLWDR.split()
                            if np.round(dem+cbh+cgt,3) == np.round(float(strLWDR[1]),3):  # 用dem+云底高度+云几何厚度找到云顶温度
                                break
                        ctt = strLWDR[3]
                    
                    LWCRF = LWDRcld - LWDRclr
                    LUT[ii] = [amt,dem,cwv,cbh,ctt,cot, LWDRclr, LWDRcld, LWCRF]
                    ii = ii + 1
                        
                np.savetxt('F:/MyProject/LWCRF/EstablishedLUT.txt', LUT[:ii], fmt='%10.2f', delimiter='\t', header='', comments='')



