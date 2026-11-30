# CompOSE inclusion list

Kept from `compose_frozen_list.md` when that file was deleted: the inclusion rules, the family label of each kept model, and the two drop lists.
Particles, nb min, nb max, abstracts, and references are in `compose_html_fields.csv`. The frozen paper and density-note columns are not copied.
Names below match the detail-page titles. For the density drop, `nb max` is the detail-page cell, in fm^-3. Every model in that table is below 1.2.

Source of the 161 ids: CompOSE family 3, Cold Neutron Star EoS, https://compose.obspm.fr/table/fam/3.

Inclusion rule, fixed before scoring:

1. Keep a table only if `n_max` ≥ 1.2 fm^-3.
2. If the same model has a core-only table and a crust or unified-crust table, keep the crust table. Names were matched after lowercasing and removing the phrases `with crust`, `unified crust`, `with unified crust`, `NS unified inner crust-core`, and `unified NS EoS`.
3. Family is taken from the CompOSE particle class: nucleonic models → nucleonic; models with hyperons, or hyperons and Delta resonances → hyperonic; hybrid (quark-hadron) → hybrid. Exception, checked against the detail pages: DS(CMF)-2, -4, and -6 with crust (IDs 189, 191, 193) are nucleonic. Their particle code is `npeN` and the abstracts describe nucleonic matter, so they are not left in the hyperonic class.
4. Each named variant stays (for example QHC19-A and QHC19-B). Variants are not collapsed to one row per paper.

Result: 109 tables kept (74 nucleonic, 11 hyperonic, 24 hybrid). 21 dropped as crustless twins. 31 dropped because `nb max` < 1.2 fm^-3.

## Kept

| CompOSE name | ID | Family |
| --- | --- | --- |
| BFH(QHC19-A) | 150 | hybrid |
| BFH(QHC19-B) | 140 | hybrid |
| BFH(QHC19-C) | 151 | hybrid |
| BFH(QHC19-D) | 152 | hybrid |
| BHK(QHC18) | 139 | hybrid |
| DS (CMF)-4 Hybrid with crust | 270 | hybrid |
| DS (CMF)-5 Hybrid with crust | 271 | hybrid |
| DS (CMF)-6 Hybrid with crust | 272 | hybrid |
| DS (CMF)-7 Hybrid with crust | 273 | hybrid |
| DS(CMF)-1 Hybrid with crust | 267 | hybrid |
| DS(CMF)-2 Hybrid with crust | 268 | hybrid |
| DS(CMF)-8 Hybrid with crust | 274 | hybrid |
| JJ(VQCD(APR)), intermediate | 198 | hybrid |
| JJ(VQCD(APR)), soft | 200 | hybrid |
| JJ(VQCD(APR)), stiff | 199 | hybrid |
| KBH(QHC21_A) | 240 | hybrid |
| KBH(QHC21_AT) | 236 | hybrid |
| KBH(QHC21_B) | 241 | hybrid |
| KBH(QHC21_BT) | 237 | hybrid |
| KBH(QHC21_C) | 242 | hybrid |
| KBH(QHC21_CT) | 238 | hybrid |
| KBH(QHC21_D) | 243 | hybrid |
| KBH(QHC21_DT) | 239 | hybrid |
| MAGMNO(PT05_Model5) | 369 | hybrid |
| DNS(CMF) hadronic  (cold neutron stars) with crust | 138 | hyperonic |
| DS(CMF)-1 with crust | 188 | hyperonic |
| DS(CMF)-3 with crust | 190 | hyperonic |
| DS(CMF)-5 with crust | 192 | hyperonic |
| DS(CMF)-7 with crust | 194 | hyperonic |
| DS(CMF)-8 with crust | 195 | hyperonic |
| OPGR(GM1Y4) (with hyperons) | 55 | hyperonic |
| OPGR(GM1Y5) (with hyperons) | 65 | hyperonic |
| R(DD2YDelta) 1.1-1.1 (cold NS) | 250 | hyperonic |
| R(DD2YDelta) 1.2-1.1 (cold NS) | 252 | hyperonic |
| R(DD2YDelta) 1.2-1.3 (cold NS) | 251 | hyperonic |
| ABHT(QMC-RMF1) unified crust | 326 | nucleonic |
| ABHT(QMC-RMF2) | 276 | nucleonic |
| ABHT(QMC-RMF3) | 277 | nucleonic |
| ABHT(QMC-RMF4) | 278 | nucleonic |
| APR(APR) unified crust | 328 | nucleonic |
| BBB(BHF-BBB2) | 69 | nucleonic |
| BL(chiral) with unified crust | 306 | nucleonic |
| CMGO (GDFM-II) | 308 | nucleonic |
| CMGO(GDFM-I) | 307 | nucleonic |
| DDFGOS(APR) | 327 | nucleonic |
| DS(CMF)-2 with crust | 189 | nucleonic |
| DS(CMF)-4 with crust | 191 | nucleonic |
| DS(CMF)-6 with crust | 193 | nucleonic |
| GMSR(BSK14) | 224 | nucleonic |
| GMSR(DHSL59) | 234 | nucleonic |
| GMSR(DHSL69) | 235 | nucleonic |
| GMSR(F0) | 227 | nucleonic |
| GMSR(H1) | 228 | nucleonic |
| GMSR(H2) | 229 | nucleonic |
| GMSR(H3) | 230 | nucleonic |
| GMSR(H4) | 231 | nucleonic |
| GMSR(H5) | 232 | nucleonic |
| GMSR(H7) | 233 | nucleonic |
| GMSR(LNS5) | 222 | nucleonic |
| GMSR(SLy5) | 216 | nucleonic |
| GPPVA(DD2) NS unified inner crust-core | 217 | nucleonic |
| GPPVA(DDME2) NS unified inner crust-core | 218 | nucleonic |
| GPPVA(FSU2) NS unified inner crust-core | 215 | nucleonic |
| GPPVA(FSU2H) NS unified inner crust-core | 213 | nucleonic |
| GPPVA(FSU2R) NS unified inner crust-core | 214 | nucleonic |
| GPPVA(NL3wrL55) NS unified inner crust-core | 220 | nucleonic |
| GPPVA(TM1e) NS unified inner crust-core | 221 | nucleonic |
| GPPVA(TW) NS unified inner crust-core | 219 | nucleonic |
| NSXM(DDME-X1) | 334 | nucleonic |
| NSXM(DDME-X2) | 335 | nucleonic |
| NSXM(DDME-Y) | 336 | nucleonic |
| NSXM(PK1r) | 337 | nucleonic |
| PCGS(PCSB0) | 292 | nucleonic |
| PCGS(PCSB1) | 295 | nucleonic |
| PCGS(PCSB2) | 296 | nucleonic |
| PCP(BSK22) | 256 | nucleonic |
| PCP(BSK24) | 253 | nucleonic |
| PCP(BSK25) | 257 | nucleonic |
| PCP(BSK26) | 258 | nucleonic |
| RG(KDE0v) | 93 | nucleonic |
| RG(KDE0v1) | 92 | nucleonic |
| RG(Rs) | 100 | nucleonic |
| RG(SK255) | 94 | nucleonic |
| RG(SK272) | 95 | nucleonic |
| RG(SKI2) | 87 | nucleonic |
| RG(SKa) | 96 | nucleonic |
| RG(SKb) | 97 | nucleonic |
| RG(SLY2) | 85 | nucleonic |
| RG(SLY230a) | 84 | nucleonic |
| RG(SLY4) | 134 | nucleonic |
| RG(SLY9) | 86 | nucleonic |
| RG(SkI3) | 88 | nucleonic |
| RG(SkI4) | 89 | nucleonic |
| RG(SkI5) | 90 | nucleonic |
| RG(SkI6) | 91 | nucleonic |
| RG(SkMp) | 98 | nucleonic |
| RG(SkOp) | 99 | nucleonic |
| VGBCMR(D1M) | 255 | nucleonic |
| VGBCMR(D1MStar) | 254 | nucleonic |
| XMLSLZ(DD-LZ1) | 280 | nucleonic |
| XMLSLZ(DDME-X) | 281 | nucleonic |
| XMLSLZ(DDME2) | 279 | nucleonic |
| XMLSLZ(GM1) | 282 | nucleonic |
| XMLSLZ(MTVTC) | 283 | nucleonic |
| XMLSLZ(NL3) | 284 | nucleonic |
| XMLSLZ(PK1) | 285 | nucleonic |
| XMLSLZ(PKDD) | 286 | nucleonic |
| XMLSLZ(TM1) | 287 | nucleonic |
| XMLSLZ(TW99) | 288 | nucleonic |

## Dropped as crustless twins

| ID | Name |
| --- | --- |
| 275 | ABHT(QMC-RMF1) |
| 68 | APR(APR) |
| 120 | BL(chiral) |
| 121 | BL(chiral) with crust |
| 116 | DNS(CMF) Hadronic (cold neutron stars) |
| 180 | DS(CMF)-1 |
| 259 | DS(CMF)-1 Hybrid |
| 181 | DS(CMF)-2 |
| 260 | DS(CMF)-2 Hybrid |
| 182 | DS(CMF)-3 |
| 261 | DS(CMF)-3 Hybrid |
| 183 | DS(CMF)-4 |
| 262 | DS(CMF)-4 Hybrid |
| 184 | DS(CMF)-5 |
| 263 | DS(CMF)-5 Hybrid |
| 185 | DS(CMF)-6 |
| 264 | DS(CMF)-6 Hybrid |
| 186 | DS(CMF)-7 |
| 265 | DS(CMF)-7 Hybrid |
| 187 | DS(CMF)-8 |
| 266 | DS(CMF)-8 Hybrid |

## Dropped because nb max < 1.2 fm^-3

| ID | Name | nb max (fm^-3) | CompOSE class |
| --- | --- | --- | --- |
| 269 | DS (CMF)-3 Hybrid with crust | 1.08e+00 | hybrid (quark-hadron) model |
| 53 | GDTB(DDHdelta) | 1.00e+00 | nucleonic models |
| 54 | GM(GM1) | 9.99e-01 | nucleonic models |
| 223 | GMSR(BSK16) | 7.69e-01 | nucleonic models |
| 225 | GMSR(RATP) | 7.99e-01 | nucleonic models |
| 226 | GMSR(SGII) | 9.79e-01 | nucleonic models |
| 355 | MAGMNO(PT03_Model1) | 7.14e-01 | hybrid (quark-hadron) model |
| 356 | MAGMNO(PT03_Model2) | 8.25e-01 | hybrid (quark-hadron) model |
| 357 | MAGMNO(PT03_Model3) | 4.43e-01 | hybrid (quark-hadron) model |
| 359 | MAGMNO(PT03_Model5) | 7.82e-01 | hybrid (quark-hadron) model |
| 360 | MAGMNO(PT04_Model1) | 1.03e+00 | hybrid (quark-hadron) model |
| 361 | MAGMNO(PT04_Model2) | 7.06e-01 | hybrid (quark-hadron) model |
| 362 | MAGMNO(PT04_Model3) | 7.29e-01 | hybrid (quark-hadron) model |
| 363 | MAGMNO(PT04_Model4) | 7.28e-01 | hybrid (quark-hadron) model |
| 364 | MAGMNO(PT04_Model5) | 9.64e-01 | hybrid (quark-hadron) model |
| 365 | MAGMNO(PT05_Model1) | 9.44e-01 | hybrid (quark-hadron) model |
| 366 | MAGMNO(PT05_Model2) | 9.07e-01 | hybrid (quark-hadron) model |
| 367 | MAGMNO(PT05_Model3) | 7.73e-01 | hybrid (quark-hadron) model |
| 368 | MAGMNO(PT05_Model4) | 8.87e-01 | hybrid (quark-hadron) model |
| 196 | OOS(DD2-FRG) with vector interactions(2 flavors) | 1.13e+00 | hybrid (quark-hadron) model |
| 197 | OOS(DD2-FRG) with vector interactions(2+1 flavors) | 1.08e+00 | hybrid (quark-hadron) model |
| 143 | OOS(DD2_FRG) (2 flavors) | 8.93e-01 | hybrid (quark-hadron) model |
| 142 | OOS(DD2_FRG) (2+1 flavors) | 8.90e-01 | hybrid (quark-hadron) model |
| 67 | OPGR(DDHdeltaY4) (with hyperons) | 9.86e-01 | models with hyperons |
| 66 | OPGR(GM1Y6) (with hyperons) | 1.11e+00 | models with hyperons |
| 302 | PT(GRDF2-DD2) cold NS | 9.99e-01 | nucleonic models |
| 310 | SPG(M1) unified NS EoS | 9.76e-01 | nucleonic models |
| 312 | SPG(M2) unified NS EoS | 9.77e-01 | nucleonic models |
| 313 | SPG(M3) unified NS EoS | 9.77e-01 | nucleonic models |
| 314 | SPG(M4) unified NS EoS | 9.77e-01 | nucleonic models |
| 315 | SPG(M5) unified NS EoS | 9.77e-01 | nucleonic models |
