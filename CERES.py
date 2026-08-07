# -*- coding: utf-8 -*-

import os
import glob
import numpy as np
from netCDF4 import Dataset
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from scipy.spatial import KDTree
import time
import warnings
from osgeo import gdal,osr
from scipy.ndimage import maximum_filter,uniform_filter,median_filter
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.ticker as mticker
from cartopy.mpl.ticker import LongitudeFormatter, LatitudeFormatter
warnings.filterwarnings('ignore')


def ARRAY2TIF(array,outfile,res):
    Lonmin,Latmax,Lonmax,Latmin = [0,90,360,-90]
    Num_lat = 180  # int(180/res)
    Num_lon = 360 # int(360/res)
    Lat_res = (Latmax - Latmin) / (float(Num_lat))
    Lon_res = (Lonmax - Lonmin) / (float(Num_lon))
    # 设置影像的显示范围。Lat_re前需要添加负号
    geotransform = (Lonmin, Lon_res, 0.0, Latmax, 0.0, -Lat_res)
    
    driver = gdal.GetDriverByName('GTiff')
    out_tif = driver.Create(outfile, Num_lon, Num_lat, 1, gdal.GDT_Float32)
    out_tif.SetGeoTransform(geotransform)
    # 定义投影
    prj = osr.SpatialReference()
    prj.ImportFromEPSG(4326)
    out_tif.SetProjection(prj.ExportToWkt())
    # 数据导出
    out_tif.GetRasterBand(1).WriteArray(array)  # 将数据写入内存
    out_tif.FlushCache()  # 将数据写入到硬盘
    out_tif = None  # 关闭tif文件



def Normalize(data,Weight):
    Max = np.max(data,axis=0)
    Min = np.min(data,axis=0)
    data = (data-Min)/(Max-Min)
    data = data*Weight
    return data,Max,Min


def drawCTT(Pred, Obser):
    
    N = len(Pred)
    bias = np.mean(Pred - Obser)
    R2 = (np.sum((Pred-np.mean(Pred))*(Obser-np.mean(Obser)))/np.std(Pred)/np.std(Obser)/N)**2
    RMSE = (np.mean((Pred - Obser)**2))**0.5
    # NMAE = np.mean(np.abs(Pred - Obser))/(np.max(Obser)-np.min(Obser))*100
    Min = -50
    Max = 200

    plt.figure(figsize=(4,4))
    plt.hist2d(Obser, Pred, cmin = 0.50, bins=300,cmap = 'Spectral_r', 
               norm=LogNorm(),range=[(Min,Max), (Min,Max)])
    # plt.scatter(Obser, Pred, c='orange', s=2)
    x = np.linspace(Min,Max,4)
    y = np.linspace(Min,Max,4)
    X = [Min,Max]
    Y = [Min,Max]
    plt.plot(X,Y,c='black',linewidth = 0.9, linestyle='--',)
    plt.xticks(x,['-50','0','50','100','150','200'])
    plt.yticks(y,['-50','0','50','100','150','200'])
    #在途中添加注释文本信息，前两个数代表文本在图中的像元空间xy坐标
    plt.text(3, 138, 'N=%d' % N, size=12)
    plt.text(3, 127, 'R²=%.2f' % R2, size=12)
    plt.text(3, 116, 'bias=%.2f' % bias, size=12)
    plt.text(3, 105, 'RMSE=%.2f' % RMSE, size=14)
    # plt.text(0, 68, 'NMAE=%.1f%%' % NMAE, size=12)
    # 设置标题、x标签、y标签
    plt.ylabel('Estimated LWCRF (W/m2)', size=12)
    plt.xlabel('CERES CRS LWCRF (W/m2)', size=12)
    plt.colorbar(shrink=0.82)
    plt.axis('scaled')
    plt.savefig('temp.jpg', dpi=500, bbox_inches = 'tight')
    plt.show()


def draw(lon,lat,data):
    
    vmin = np.nanpercentile(data, 0.5)
    vmax = np.nanpercentile(data, 99.5)
    data_crs = ccrs.PlateCarree()
    fig = plt.figure(figsize=(7, 7),dpi=500)
    ax = plt.axes(projection=ccrs.NearsidePerspective(central_longitude=lon[1015,675],
                                                      central_latitude=lat[1015,675],
                  satellite_height=35785831, false_easting=0,false_northing=0, globe=None))
    
    xticks = [-150,-120,105,-90,-75,-60,-45,-30,-15,0,15,30,45,60,75,90,105,120,135,150,165,180]
    yticks = [55, 60, 65, 70, 75, 80, 85]
    grib = ax.gridlines(xlocs=xticks, ylocs=yticks,linestyle='--',lw=0.5,color='k', alpha=0.5)
    grib.bottom_labels = True
    grib.left_labels = True
    
    ax.add_feature(cfeature.OCEAN, color='lightskyblue', alpha=0.6)
    ax.add_feature(cfeature.LAND, edgecolor='black', lw=0.8, alpha=0.9)
    ax.add_feature(cfeature.RIVERS,lw=0.7)
    
    unit = 'W/m2'
    ticks = [0,30,60,90,120]
    ax.pcolormesh(lon, lat, data, transform=data_crs, cmap='Spectral_r', vmin=0, vmax=130)
    plt.show()
    fig.text(0.78, 0.82, unit, fontsize=16)
    cb = fig.colorbar(ax.collections[0], ax=ax, location='right', shrink=0.80, 
                      pad=0.03, ticks=ticks)
    cb.ax.tick_params(labelsize=12)
    fig.text(0.065, 0.26, '60°N', fontsize=10.5)
    plt.savefig('temp.jpg', dpi=500, bbox_inches = 'tight')


def plot(LAT,LON,data,title):
    GRIB = np.zeros((720,1440))
    Count = np.zeros((720,1440))
    
    for index,(lat,lon) in enumerate(zip(LAT,LON)):
        row = int((90-lat)*4)
        col = int(lon*4-0.001)
        GRIB[row,col] = GRIB[row,col] + data[index]
        Count[row,col] = Count[row,col] + 1
    
    Count = np.where(Count==0,1,Count)
    GRIB = GRIB/Count
    
    # 创建地图
    plt.figure(figsize=(15, 7))
    ax = plt.axes(projection=ccrs.PlateCarree())
    
    # 添加地图元素
    ax.add_feature(cfeature.LAND, edgecolor='black')
    ax.add_feature(cfeature.COASTLINE)
    
    # 创建经纬度网格
    lon_grid = np.linspace(-180, 180, 1440)
    lat_grid = np.linspace(-90, 90, 720)
    LON_GRID, LAT_GRID = np.meshgrid(lon_grid, lat_grid)
    
    # 使用 pcolormesh 绘制数据
    GRIB1 = np.ma.masked_less(GRIB, 0.01)
    GRIB1 = np.flipud(GRIB1)
    GRIB1 = np.hstack((GRIB1[:,720:],GRIB1[:,:720]))
    vmin = np.percentile(GRIB1, 0.5)
    vmax = np.percentile(GRIB1, 99.5)
    pc = ax.pcolormesh(LON_GRID, LAT_GRID, GRIB1, cmap='Spectral_r', vmin=5, vmax=60, transform=ccrs.PlateCarree())
    
    # 添加颜色条
    cbar = plt.colorbar(pc, ax=ax, orientation='vertical', shrink=0.91, pad=0.03)
    # cbar.set_ticks([4, 0, -4, -8, -12])
    cbar.ax.tick_params(labelsize=16)
    # cbar.set_label('LWCRF (W/m²)', size=16)
    
    # 设置地图范围
    ax.set_extent([-180, 180, -90, 90], crs=ccrs.PlateCarree())
    
    # 添加网格线
    xticks = [-180, -120, -60, 0, 60, 120, 180]
    yticks = [-90, -60, -30, 0, 30, 60, 90]
    
    # 设置网格线的刻度标签字体大小
    ax.set_xticks(xticks, crs=ccrs.PlateCarree())
    ax.set_yticks(yticks, crs=ccrs.PlateCarree())
    ax.xaxis.set_major_formatter(LongitudeFormatter())
    ax.yaxis.set_major_formatter(LatitudeFormatter())
    
    # 设置刻度标签的字体大小
    ax.tick_params(axis='both', labelsize=16)  # 设置刻度标签的字体大小为20
    
    # 添加网格线
    # grib = ax.gridlines(xlocs=xticks, ylocs=yticks, linestyle='--', lw=0.5, color='k', alpha=0.5)
    # grib.bottom_labels = True
    # grib.left_labels = True
    
    # 保存和显示图像
    plt.savefig(title+'.jpg', dpi=500, bbox_inches='tight')
    plt.show()



def Hist(array):  
    array = array.flatten()
    array = array[~np.isnan(array)]
    plt.hist(array, bins=30, density=True, alpha=0.6, color='g')  
    plt.xlabel('Value')  
    plt.ylabel('Frequency')  
    plt.grid(axis='y', alpha=0.75)  
    plt.show()  



# 散点图对比
Weight = [5.25, 24.86, 33.55, 39.32]
data = np.loadtxt('F:/MyProject/LWCRF/EstablishedLUT.txt')
LWCRF1 = data[:,-1]
data = data[:,[1,2,4,5]]    # 1,2,4,5
data,Max,Min = Normalize(data,Weight)
tree = KDTree(data)

files = os.listdir("E:/CERES_CRS/")
LAT,LON,LWCRF2,LWCRF3 = np.zeros(840000000,),np.zeros(840000000,),np.zeros(840000000,),np.zeros(840000000,)
# LAT,LON,LWCRF2,LWCRF3 = np.zeros(84000000,),np.zeros(84000000,),np.zeros(84000000,),np.zeros(84000000,)

# read the CERES CRS files and apply the proposed LWCRF algorithm
L = 0
for file in files:
    
    if files.index(file) % 100 == 0:
        print(str(files.index(file))+'/'+str(len(files)))
    
    CRS = Dataset('E:/CERES_CRS/'+file)
    lat = 90 - np.array(CRS['Colatitude of CERES FOV at surface'])
    lon = np.array(CRS['Longitude of CERES FOV at surface'])
    LWCRF = np.array(CRS['Longwave flux - downward - total sky'])[:,-1] - np.array(CRS['Longwave flux - downward - clear sky'])[:,-1]
    DEM = np.array(CRS['Altitude of surface above sea level'])/1000
    CWV = np.array(CRS['Precipitable water'])

    COT = np.array(CRS['Mean visible optical depth for cloud layer'])    # Mean visible optical depth for multilayer
    COT = np.where(COT>400,0,COT)
    COT = np.sum(COT, axis=1)
    CFR = np.array(CRS['Cloud Fraction'])
    CFR = np.max(CFR,axis=1)
    CFR = np.where(CFR>1,1,CFR)
    
    try:
        SSFfile = glob.glob('E:/CERES_SSF/*'+file[40:])
        SSF = Dataset(SSFfile[0])
    except:
        continue
    
    CTT = np.array(SSF['Mean cloud top temperature for cloud layer'])
    CTT = np.where(CTT>400,np.nan,CTT)
    CTT = np.nanmax(CTT, axis=1)

    TEST = np.column_stack((DEM,CWV,CTT,COT))
    TEST = Weight*(TEST-Min)/(Max-Min)
    
    # t1 = time.time()
    for index,pixel in enumerate(TEST):
        
        # if invalid data, continue
        if CFR[index] + LWCRF[index] +  CWV[index] + DEM[index] > 300000:
            continue
        
        if np.isnan(pixel[2]):
            LWCRF2[L] = 0
            LWCRF3[L] = 0
            LAT[L] = lat[index]
            LON[L] = lon[index]
            L = L+1
            continue
        distance, INDEX = tree.query(pixel, k=10)
        
        LWCRF2[L] = np.max(LWCRF1[INDEX])*CFR[index]
        LWCRF3[L] = LWCRF[index]
        LAT[L] = lat[index]
        LON[L] = lon[index]
        L = L+1

np.save('LAT',LAT[:L])
np.save('LON',LON[:L])
np.save('LUT_LWCRF',LWCRF2[:L])
np.save('CRS_LWCRF',LWCRF3[:L])

# drawCTT(LWCRF2[:L], LWCRF3[:L])
# plot(LAT[:L], LON[:L], LWCRF2[:L]-LWCRF3[:L], 'Difference')


# load the latitude and longitude grid.
LAT = np.load('LAT.npy')
LON = np.load('LON.npy')

# evaluation
LUT = np.load('LUT_LWCRF.npy')
CRS = np.load('CRS_LWCRF.npy')
plot(LAT, LON, LUT, 'LUT_LWCRF')
plot(LAT, LON, CRS,'CRS_LWCRF')



drawCTT(LUT, CRS)
plot(LAT, LON, LUT-CRS, 'Difference')


















