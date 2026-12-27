"""Embedded workbench page + skills (generated).

Why: the v1.2.0 exe was built on GitHub Actions without --add-data for
workbench/ and skills/, so _MEIPASS/workbench/index.html did not exist and
http://127.0.0.1:8765/ returned {"error": "not found"}.
Embedding the assets in code makes the exe work regardless of packaging.
Regenerate after editing workbench/index.html or skills/skills.json:
    python scripts/embed_assets.py
"""
import base64, json, zlib

_INDEX_B85 = (
    "c-pO6YjYD<n*Od|(K#^V?nP=_Hh7@rR!x$bs$?pcnZ;AJTPy`F^^w$Z-_qT(r4gz!nSgC#unE~fh!Y?Il41g8H`#??6RPH??5Jh)"
    "iNCP#dro(&CE0+f`GBo%o%i;<_hY7B)17kAbg57aEVG!I!e4@^*;SSNrIvg1JyM*iQB5ySSv1gua!vDm8mOcmRC0$2oM*3X&7vxq"
    "HRzn{cmWa0jvY`Nj?Ec*P*Zg}Ym{k@J!B2r2n@~4`DM+dY94t6Mqtw7yLF!m;e%V9$7|urec|s9gznl8okx$l7Z$r;{k41HyKwP;"
    "r$+hN%#<HA@wehRPS7elrsDy}8nvjRYu-#Dmn&73ePen)pZ^U!lr>LR_T?w@rSWliG!2_7`zFRFCMR@w3>ty5k4{p(G67Fk9i9%C"
    "jvPEf;Yll(m3`xt!}$vGDQUo_a`;gG;1PIoW`IehbmY)jJM%BClGDif#$OD(s+1g0r(O=;v`dcOY+0IDHEd<9Pyt|a70oitrs6mK"
    "fLgh_ktOdMWzX@QN+A5Z_7*ir*4J!5=Tpz96iQlors_F$TUTZ^Pej9{0y8*z2JNMG2AxE`mTvg2sWp{~NgIW#<|_Gdw^7hcqiW|2"
    "5a%mpa18YduBPj#YW|?x5b}rNP@;4YIF^!!*S=#Ky1=C%WKsdy=H@)$i$6eWzQs%eyQz{t0$gHK+cIEPrLDB4fUHzVou6<U?Tn=v"
    "cA|FGGxP%f$bqi#CZIWBP`7MfnHU>GO)H)-F%F-&aiDykCGE^_Evg%uXlV@|Z%Td)38fa3vomX8+HPlL43gFm-1t_Cz}W?r2suyF"
    "jk?bfPb(E+k|4|Utc|CUJCs6B7!&fKaoe!ndXNohBhWmmWqoSWa?nbQ`c*nI;z%Eii@oT5IHh*Vlc1Ua@m;Ee^7b%1kRNe4?yFQP"
    "vB0tCGZ)bJg>v2VfzEXd7Lt)b49NIjB3Q2096v~l4?M^b7of3&=UX|PD-laSaNJ>oAZ()`oufvz7AU_N11)6V(o8e$GW7CLaHGUr"
    "jnn1jNu--GfbJFDaJc7&Nkn4+v6#J3Y7Jyn^d9i(<yOgb$}@%M<>PoSRskAi9OHDK=~P>DHK-jq;8v!J>rqw#7$Kt(>PF6TY=?cH"
    "O+FPc2O}(4@)n#~>Qzi<PSNUt1FZcT)b74a{nZX&JP$iS0I+(Q^5IdJYJoVBg=Cjl@t8!MfLe$`yRRam%bl6N>gCKxZJByr-%E^^"
    "c4lgnx1*_1-Yc=_V=rYj85(GQpt-@hd~piBBa}_e_f^7*B`KymUep1@wfmioZ?{&@;&ZsNzV*|0-T7PL>9y|NZ}3&;;ra0Hm2my+"
    "*7eh%2k^x1h^!4=C7^;C)X0Ds&ak_7XZy+5-3zx8GLA%i81sV&j$Jm5@{CHLw|Z4-mzzi7y(p1lT9c_!P8&f0R>Noj6&H1ZvSq+G"
    "8DUB{W@F}9R&ll%FXm<8>6!E4`p?{KU@#76`wp|@BgOE{Vz~DG_QIX;!GCRi_CMPnU)+AOx_x7roAYdQne*vv+}v7P4p;8LVGiKd"
    "oy+0Mx7{nhY~6g+c{tzw;l@AaKMGfuyC1IrYMr02!D0UG015EiUO(Nva-n-=J@U<^^WZ}upBe=PnWC&vGqeL|hT25Hc}gWNs6Gd="
    "O9Y6-GOal#z@n10j)FCJLYC!cn~UJZ&Xcdek<T`lh=BP~b|8Xj0F0bUg)l*pdlHYpG-jIAu2S^I_Js%G%IAqui9`A|EIT?S0(-XL"
    "qe|>LxYZ~RD7pR1rSQzHG!k1^Kc4J7KA-U4MI*<q7@l>M`aZav1<8$j+xKpA*G`Oui)WvHdaX}4bTeuOHrI{@kg{aJ>ky`KWN^fj"
    "-#dm=c=M{jvTggP+u_Osz!sdl^~J{az5C$JbhZH0NwD=0f`%5n2lMP8B8*#jbD{g=_rNE-{Sjo|27fyWueUz?KHrB)q!{a4sVssb"
    "^Ln`q{U%`OFunTlcs@C8;Dr4q&esjbAza@K7a*w5bsm1w{d}SG2(Z2tE}z*MV=mbrgt!;W!%6q_o3Fx0x52#d-tx1}tB@cZ-lq%8"
    "-K9^$bKi%H3o+Eo;o0-3(3x9_9$OoCw;x=@bc>7M_WA~TVe$Uf+O_cB*PQ=9=1;@R?Y}<me)**H_&VScKK{>CmPNmzQpMHeg>_|I"
    "7CIXn;kg?-I62V#nQ7c42E5D(y4M$;eshI;GoHT^vNxc%6Tx%lK-i(dAh~^-gA<;<+S!=z{Ji*V^V-w-rEulP&M)6}&&`8@oz1IQ"
    "!2q`#f5RMGS%tE*y?!3O5DVKew|s4uPJ;sIbzUoC^LFqwYPzeNpPxVzP>(mSBL<({+xij;(jrg4aP>kuV^XxxIT=_l3SPSo-ABwF"
    "9?QZ%u;TyDe%|XFFGJcRytp^Ql*r3zyk1^oPP{rKwwKuDKx|><S4P;Ikv3-MgWHJWM?Z%P8++E6i~RJ}^o^|jVy^&4beHz5ZA5sb"
    "FC3G)@`9q+!%lbVC6k^=LAbJ<25(QyJRCmzc>M_Ocr{)=tmvjWlGQ9Mp-S!$tOb~fP<A)2{!>^c9MA2IBaYEn6uOId!Y_Z>rSYT0"
    "X(%tl6^r+J=<m=z!n>FGFcQ6w`y|<$Vfb@|t*(mhlwrcK1G!3r-<uRazR`SJ7e``+MkIMwGwT#hkH!wB$E!g)Lz^R6_~9$ZM%YEi"
    "$Z_WQFTdV?eEZc{Ixe+OXs$bw#cM8Q#C8G-6^{i}cj;2NIS(zo^XL<pmWE0(TMJZ@TB>lhhdOImRpu7-9n5=Xpc3xB@c!9k65W3C"
    "1$5b=y1kbs$a_xs=+X{NknM<n8VHE)>e|*%-*7U-gB@21tl9AOQKaxO*3!L(@$p}_y>u_%3ZGnN>LeUs$BfB$uyHhAB+8!Q2E`0a"
    "#e&Z#OqGzVkc`1^>+IQee6`h3j!ceao64bsW9=*eY;xVzW5){_m{R>f*sp@<;%@P2=u#n5soP8m0TdLiY#HbYky@Odn(BU$sV)_$"
    "DI2y;y|<>{edmCBvTwE9-vYWeDeiCCbWZpkOt_*X2hKYVUVu&;7Cjnxuy=}5TiD;S+R-xhANEP)%1gww<EqKSTWqCnXEeWQmxV+{"
    "%{4?<3u;-%4Z!}k)B+!IO+8hc(~Ll<(4bu7hgz_9;K3~4)_kQ!-sG3IxoL=cq7aC9NCgdfkAC1gHpycD5y-#gUazuaY}Zi$0>1S`"
    "X)J>=mMCT6T(kwmCnJ|-L9&RV<w*3YQ=n|S4RFW$>RO;hDtj`@2EafQ&|Q?&q6o*?VWT3x=E0UO2|*3!F#+NIz2`ZehzxL5cf3=l"
    "MDo`3^dALsz>|GgFX}!g_GnP|Y$mFZ83L29&7#x_yk_KXJ<<qqCZo|_Efv82__K@!FG5j0$(Pdb!GH4|8&~!HEnUX@Cdj3B{LGW5"
    "%@giq0RxS2Qcl;s`)&B}A;}VFhDhy<z;U2bYd67UV7Vu0p2=IB<k>cz-lGM#8Pve~oF!=JW7((PEcHM*U<uNPU`j2ZyCN02eKa{s"
    "vMq~(99<!QeE;Y)$>ME^LRxLYVj!K(x|}?nFm!H6vVj7$Nu}gg3~cV>eA^7qp5c83EJ)BpR#dh?H?VYf`v%t87aPe5hD^)|%*a0+"
    "eg8d(LQHp~(iB^1>y(t?SzOaGwb;7epIMMA2vb}DA%gg)6D$oe9($X#)T>JBNMBKcXeuIr1A93uJtG|G=<hCztKqq8QT(BMnDuU-"
    "^%_HKXTJ`b%z7$;5^XRVW(^i>SN5o1Hv<r{S1)0&Mp;q|D?$W^6eT#183^@z%U}w(DGq3mwVOltU=kAzR-h#OETf4Bh`=Sr$i?+0"
    "ox(3?9-pxFMiwmusN}{0Rc|0@auYr^3z6Q*#6m1*7P73Nu*1*;*-=1xkTV|~2kr0ifqp}&%|;X!a{#aY>tE}Ur)1Zzo+xQPojfQ("
    ")Ujid?0aREU{zHN3#=N2Lj`^)OAhQnI;7OVH6u&8zEs0o$>)`j-e>?S52Qn1p@jHPUtvatvb!|jU0cE}ef=xUkWX(u{cJudfiLo1"
    "Vg_5lLH)?@EM{E%<Edz3;|JqBAjGNT?SNV$vF1+jon1P0iX1zRwZ7-4Wb==F6{r#WLLk?{K}H3AhW8n)A19X^QRU$9MBlLci}(vI"
    "P;elTZD&s8b)`=`e@MIRK=20=hBnTI(~(9|x51kUfG@t(T<qOYJv_g)aWTFzTIw^jk5emB*zYT2k>RqXxniIePxjqdVK0S2vIMhM"
    "ATvAwOz3&x#mC|5c>=RliC??31BgmIZt=16q$Gdf7`90Iw2E)d_U6sxu5Aa0rY`{_m%_l4h$(2YTlZ^Xi!B@&!ttGC<TspZID+JW"
    "sL9whg4%(+BxOIWJCJ&4^VYRn<oO;=G#qrQmN@nGM5iGy^}cFx4I^t)zUo=T+$CyR1Ln7ku&dKF87)q^iC+%Fu!7$)+uFjECe%Dy"
    "QOUm4z6KlC%%6R#i~CzfJE^u6&GhlFD%TfaMdMePQ=?k(C48RnGj?{+G2=MbhnJD)c65>7h;n%t+=YJ*_{@vg$DkfXyqCkpg>dmc"
    "zj=->r&llRc=_6A*uVvHWSk3AsoG+>r9>H)jWtwyc4s*?)lWd-=-X!AKKg#L#w1gMrY74JbP_lkEm#mP1cRKp@z4MIPW0{jr4L}|"
    "gJ%(0zhOEh@z?-3sAtx$n`U-gI-ZT%)X=8F_XADVojKcdG}sEQx{rSfWJc$Z30o@&=)mGf9PW)s7q7d#2PG?{*w>Eu@+(R4B%gGM"
    "^v>Dt-=Bw)DUrm1`w%zFXg%+r{&-7^g{E^YmL^vWGoYU6tHswoghJut>O`xK*F4~}^nzbH<-0V_Nx-9Q*5Qr#p(JGlmZ|=Zg|(M$"
    "fF=_rj_hywvZ1#}q$q=X(xMH=A53X{m6HE51vn80OL>Hl-)FF`iw(8d08La?#myZi6+dYp>5ixRvg<jP8x-P%dOE+vmoKO?B!UP#"
    "dAtG^(vdLG>xT0btl_s5U@-m>cxsgYzpDQS+a|UZ"
)
_SKILLS_B85 = (
    "c-p<1SyLNV7RTT7DO5ZsWwUsjH=Kzl%y?WW!^Ck-<v|$6Q5g_}@FcF(R7s!}w1IXcAtVG65VgdvT_47Mmww7unA5bu-IDrBoto+g"
    "yMVs^zvuq?-m~=Se|}*w{0jdJh7r@;$e#=&mUpIwg|F_9j(jQo^^I|L{;hfCgLsWz?g-nbC=e(9%I)<f<Knz{O^BTdr%miXK)%TB"
    "wYhoAn-$aYs>!@04#6oO+Q_0r@!sUry~*We>36=mfp@QP)P=Kd#O?5nYqVXY<s2=iajJYPwY*|pTwWDb_*RF6iyy6C`HUZ}KD=S2"
    ">#g6LJAY)FkJdHhaO1ry;&%D^Cj5__a90s~Hh*t=aq3t&_R_MAullg3L(6seBl4XJi6b2H@vRixOR^m0@}M&U2LJa<6|7@gvEq%W"
    "kU2-q2)?wbVJ!zx{%8!Rvy)S_;1qIOg4HAB;==Y3Dg_be#oHym8AskI1Ezc)1<awv^+GtV6(MO{;Eg=W`{+eUb!WP1CkO-4K}^U8"
    "(RCK@TS=otFKRdt6r9@(a&md)HXNX-7qAJ<zzQ~$$-ty=wp4)e)dpB9ogiu8jhQvU6@a_>PL>5sCNBpzP*X2p5BdQknUb{syJ<~M"
    "2@aolc09+ly`{nn1-yK{{%K$-hH4SCd&1X(*k2SPDRL4;rvU~s<s5Qo!wBoe?V%=a{Tx#_HIHwM6t+M4n)WgAmq{apDs5V}Q?Aa}"
    "z2J=as+B=b>7iuYhLqNe-6Kux$a;ya)g(`>!tR;z&HSv{{Lb)$VQR@@cx`?^^L}>TFk^Z*V}2*ykNw*y=tKStawl=PMw+YuA)itX"
    "@(<0U7uCm_sNzTk`#A9AB&kLf_7V=arA-AZqnEqVenD<0Uq7Lp65rToMOoPlidZp(tX|BX^ka6HQ*|@5n3mptHEaHbZmfafD%8Gx"
    "J!Y7mHoW|1^7+)vYs2KyhneToI9NiBI<2h3;bb6FP9TRiP*o>lqxUrt`(efSfl2H8=ik7xUQHWdIk&3=2TxiY1Jh?!IU;o_z1WOu"
    "V)N%0)3D{$Q{6?gWp2qr&f3W3L|ZMsS`y-C_%w?%A@PTEyO26#K)REcGa5!yFIr=oXyL?;a1ux76-X@c<)&H?ZCue#2J(Bbm#^lK"
    "*MX{sh-;zbE-7vzcOFMeESII6L=i)WP}YmwxF&K>pT1N&o-Stp`nO@(_y#-=X@-#V?C&%GU=X?!le6hn(2K-`CK4~qbMxOBEf(1J"
    "wDp^MwvYV<A)UkN4va#9EwCQPu9W+(4;rO<SF+EL)Qi;vO{^%F6XFgM&R};?h1AyzM$1ozr$)>C!wG4)U=2d?EZNH-CD)d7VhifU"
    "sc&Zg{dX@Am&5LBa#HR_wP^auyl6(g2y!~WJQZ3}D3TUU3wGpA2uUYNZ3?j>*^Du0b;-+tu{HGq_DCzRXA3t^T1<~UZZ%IHvJsCL"
    "CEIw<1*354=Gau%N%BGnwHde+;tCJWRMZRBW38}AYl}2eq9s-v(~rM0Ju{Jl_*#L4FZoWE+QNc$M~Ya;?ZUnstK#XIMUHN;v|jk0"
    "XvKGTEO7DyM=LB>CJh}O6VDI?vQivkyI^G%++E^5zDz|?Cs<>BbM?vPWz@97*6(?@voyD2HqAll3Jyhu(_fAMF&h46UR^LPVNVE>"
    "AW~{Wxl0e7BpIdq4%TZOxxAdzAWgk!jcTIx%Ct0R{@H@FUWn^zK8*8#{SaIw&keg11@@`y7~9<pPzq&*15=mNi_w@SM%1=}@<(u4"
    "g^y@^%0n*>QQ#T{{jeayWl0b!lQ?PT;cnK^yVaHx8Yrk2r*Tc3{$g7F_Wi6BjZ{#*oL`uSyog@f`FcULzg)wy0)#QXlO~Y_1C(4`"
    "&T4?7UZnbF@RL*bre=EIJ;UP_1CBS!?7Ru<MbbJ$*9Tw*l)pGtha<z+>xkPy?knbt=dKA9sTNaJFIo?VrX>dSlZ5n!NbUFqTPRf#"
    "vX|1TP@sYwMZD)m^)LV#kSyG4D~=yiP%lOghi1e#_Q{?Naao*E>;25We=9anTRte%XgMOde0bN+KqHrwqv@-o7m-Ip6Orttouqo7"
    ";*&qQS)mk>#7sI>k#1#nT|aBf(Xa*eV$?S;N2No)w%60lflVE)!Lw9e?hgK?L!2s$EzwL}dIgVa=Wrx&Ie=pae6=BKXY}jkC?`?m"
    "0YfP3h3(1k*yvi892CK3!L@}W3A%Qs=D_#;q9Hd!z(DE?!maQF1ST*Uhp$MInHluVqwwQHi0cGz{QmIpNMQ?>05ygXYtX_zEjQG*"
    "-A(678iLP@IPS;k16&Wn&cLY*vs2wYgJRDyW%U9!s^O42lVAzo3c+*6Q5U1{>i7+^GAL@Xt&AfVkS!`(js4DMkG2ApilAPQ`sV0R"
    "w^RET_7`L+(B0Qe%{{#5y32i3IDM-B*J{Ysz?)IL*}{z-+Tu_;2zTSXEOI$nA22B=kpmk>Suc3wn&E{xl8g_8muQJyVP6D$J#YtY"
    "hmhkyh;&f>P)G#XX=&FC3UY&F^};rx6&rRRqhy<woydKn)_%Sjf|9#@b5BgPuMZ?!U<J}%VdWY!c}4GekfvV19%uzdE(+LsfNUvT"
    "QhVJ%3)_%^lkgFoH6F6@avE>vg|HP;E6OoHQj%#a@_DA9Ua0!!^LG_SkKfPlNcBHo-QcU6;GWfJ-HalM2IVS3E)7RU^iN!cujj?;"
    "&+7og#W!|kCnWT&V9+z60-=^!^dkC56H&ea?l~*OApwY~^~{=aaq@aWTDSOuz0@WfSJ-MJr6hzuX2tYbUePogq^TFJ$C_xt^XD5^"
    "Qm;>q)=iB_no-)`!od`|$icp$t(LM7?dR2G+6q)mLA^NjF9kRcR5Cq~{BE3H7aTrRuBk%Gi`|-#8&$n1=*9K`EKzbowBur@vT}JP"
    "rvaKep_;fqJSxf8LYj>_YNt>9BB7N6r-E7$90_21200ywt5N$Y{L1`Z@UylegJlZ-zaf3`<Np9^uPI9"
)

def index_html() -> bytes:
    return zlib.decompress(base64.b85decode(_INDEX_B85))

def skills() -> list:
    return json.loads(zlib.decompress(base64.b85decode(_SKILLS_B85)).decode("utf-8"))
