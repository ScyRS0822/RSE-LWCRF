This repository contains code and dataset files used to re-produce the LWCRF method proposed in the RSE paper: https://doi.org/10.1016/j.rse.2025.115107

Please click the 'Open commit details' button to view necessary explanations of each file.

Basic Flow:
1. Run EstablishLUT.py to obtain EstablishedLUT.txt;
2. Run TIGR_Validate.py to obtain TIGR_LUT.txt;
3. LookupTheLUT.py: Read EstablishedLUT.txt to creat a KD tree and validate the proposed LWCRF method using TIGR_LUT.txt;
4. CERES.py: Apply the method to CERES CRS dataset.
