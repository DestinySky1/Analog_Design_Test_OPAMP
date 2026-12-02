* 180 nm OTA. Hand-wired transistor schematic (RNL 0.4).
* @RNL(type="header") { @VERSION("0.4"); @USE-PACKAGE(name="rnl-std-all", version="0.4"); }
.subckt OTA VDD VIN VIP VON VOP VSS
Iref VDD VBN2 27.027u
Rbn VBN2 VBN1 11.2506K
Mbn VBN1 VBN1 VSS VSS nch W=34.3035u L=0.693u
Mbp VBP1 VBP1 VDD VDD pch W=72.506u L=0.54u
Rbp VBP1 VBP2 12.3686K
Mbc VBP2 VBN1 VSS VSS nch W=34.3035u L=0.693u
R2 VDD VOCREF 285.714K
R3 VOCREF VSS 285.714K
Madp VBN1 VOCREF VDD VDD pch W=4.60768u L=0.42u
Madn VBP1 VOCREF VSS VSS nch W=0.126168u L=0.42u
M11 ptsrc VBP1 VDD VDD pch W=357.126u L=0.3u
M64 ptsrc VCMFB VDD VDD pch W=4.92912u L=0.3u
Rtailp ptsrc net11 18.9329
M12 net1 VIP net11 VDD pch W=98.868u L=0.18u
MPbal pdiv VOCREF net11 VDD pch W=305.802u L=0.18u
M13 net3 VIN net11 VDD pch W=98.868u L=0.18u
Rbal0 pdiv net1 11.5477K
Rbal1 pdiv net3 11.5477K
M7 net8 VBP1 VDD VDD pch W=481.362u L=0.54u
M5 VON1 VBP2 net8 VDD pch W=35.0154u L=0.3u
M1 VON1 VBN2 net1 VSS nch W=36.8613u L=0.3u
M9 net1 VBN1 VSS VSS nch W=180.138u L=0.693u
M6 net9 VBP1 VDD VDD pch W=481.362u L=0.54u
M4 VOP1 VBP2 net9 VDD pch W=35.0154u L=0.3u
M10 VOP1 VBN2 net3 VSS nch W=36.8613u L=0.3u
M8 net3 VBN1 VSS VSS nch W=180.138u L=0.693u
M72 ntsrc VBN1 VSS VSS nch W=88.179u L=0.42u
M65 ntsrc VCMFB VSS VSS nch W=250.586u L=0.42u
Rtailn ntsrc ntail 18.9329
M70 net8 VIP ntail VSS nch W=141.386u L=0.18u
MNbal ndiv VOCREF ntail VSS nch W=224.546u L=0.18u
M71 net9 VIN ntail VSS nch W=141.386u L=0.18u
Rbal2 ndiv net8 3.16729K
Rbal3 ndiv net9 3.16729K
R0 VOP VOC 166.445K
R1 VOC VON 166.445K
Cf0 VOP VOC 0.288535p
Cf1 VON VOC 0.288535p
M62 net21 net21 VDD VDD pch W=184.87u L=0.64713u
M63 VCMFB net21 VDD VDD pch W=184.87u L=0.64713u
M46 net21 VOCREF sx46 VSS nch W=63.4739u L=0.32356u
M45 VCMFB VOC sx45 VSS nch W=66.2033u L=0.32356u
M59 net23 VBN1 VSS VSS nch W=192.682u L=0.6u
Rse46 sx46 net23 1.12886K
Cse46 sx46 net23 10.9883p
Rse45 sx45 net23 1.12886K
Cse45 sx45 net23 10.9883p
M44 VOP VON1 spair spair pch W=131.446u L=0.3u
M36 VOP VON1 VSS VSS nch W=19.6u L=0.3u
Moqn0 VOP VBN1 VSS VSS nch W=87.045u L=0.42u
Rxs VON1 VBP1 214.286K
M43 VON VOP1 spair spair pch W=131.446u L=0.3u
M42 VON VOP1 VSS VSS nch W=19.6u L=0.3u
Moqn1 VON VBN1 VSS VSS nch W=87.045u L=0.42u
Rxt VOP1 VBP1 214.286K
Rshare VDD spair 1231.06
C0 VON1 z0 0.1041367p
Rz0 z0 VOP 1.903063K
C2 VOP1 z2 0.1041367p
Rz2 z2 VON 1.903063K
C4 net8 z4 0.08161741p
Rz4 z4 VOP 4.345954K
C5 net9 z5 0.08161741p
Rz5 z5 VON 4.345954K
C6 net1 z6 0.5336951p
Rz6 z6 VOP 0.1519594K
C7 net3 z7 0.5336951p
Rz7 z7 VON 0.1519594K
Cservo VCMFB cmlag 0.7997651p
Rservo cmlag VSS 1.645826K
Cphase VCMFB phaseaux 0.843023p
Rphase phaseaux VOCREF 0.127574K
Cshare spair fcouple 89.95391p
Rfeed fcouple VCMFB 0.02339698K
* @RNL {
*   &VDD @REMOVE-FROM $PORT_FILL_SET;
*   &VIN @REMOVE-FROM $PORT_FILL_SET;
*   &VIP @REMOVE-FROM $PORT_FILL_SET;
*   &VON @REMOVE-FROM $PORT_FILL_SET;
*   &VOP @REMOVE-FROM $PORT_FILL_SET;
*   &VSS @REMOVE-FROM $PORT_FILL_SET;
*   (0,7) @TEXT("Bias generator and half-supply reference",size=2.2,halign="start");
*   #Iref @PLACE(8,-10) => @ORIENT("R0");
*   #Rbn @PLACE(8,-30) => @ORIENT("R0");
*   #Mbn @SET-SYMBOL $NMOS;
*   #Mbn @PLACE(8,-54) => @ORIENT("MY");
*   #Mbp @SET-SYMBOL $PMOS;
*   #Mbp @PLACE(36,-10) => @ORIENT("R0");
*   #Rbp @PLACE(36,-31) => @ORIENT("R0");
*   #Mbc @SET-SYMBOL $NMOS;
*   #Mbc @PLACE(36,-54) => @ORIENT("R0");
*   #R2 @PLACE(62,-19) => @ORIENT("R0");
*   #R3 @PLACE(62,-45) => @ORIENT("R0");
*   #Madp @SET-SYMBOL $PMOS;
*   #Madp @PLACE(84,-32) => @ORIENT("R0");
*   #Madn @SET-SYMBOL $NMOS;
*   #Madn @PLACE(110,-32) => @ORIENT("R0");
*   %bias_VDD_0 = (8,0);
*   %bias_VDD_2 = (35,0);
*   %bias_VDD_3 = (36,0);
*   $JUNCTION @ATTACH %bias_VDD_3 => @PLACE(36,0);
*   %bias_VDD_5 = (62,0);
*   %bias_VDD_7 = (84,-22);
*   &VDD @WIRE(mode="straight") {%bias_VDD_0 #Iref::p};
*   &VDD @WIRE(mode="straight") {%bias_VDD_0 %bias_VDD_2};
*   &VDD @WIRE(mode="straight") {%bias_VDD_2 %bias_VDD_3};
*   &VDD @WIRE(mode="straight") {%bias_VDD_3 #Mbp::s};
*   &VDD @WIRE(mode="straight") {%bias_VDD_3 %bias_VDD_5};
*   &VDD @WIRE(mode="straight") {%bias_VDD_5 #R2::p};
*   &VDD @WIRE(mode="straight") {%bias_VDD_7 #Madp::s};
*   %bias_VSS_1 = (8,-66);
*   %bias_VSS_2 = (35,-66);
*   %bias_VSS_4 = (36,-66);
*   $JUNCTION @ATTACH %bias_VSS_4 => @PLACE(36,-66);
*   %bias_VSS_6 = (62,-66);
*   %bias_VSS_8 = (110,-42);
*   &VSS @WIRE(mode="straight") {#Mbn::s %bias_VSS_1};
*   &VSS @WIRE(mode="straight") {%bias_VSS_1 %bias_VSS_2};
*   &VSS @WIRE(mode="straight") {%bias_VSS_2 %bias_VSS_4};
*   &VSS @WIRE(mode="straight") {#Mbc::s %bias_VSS_4};
*   &VSS @WIRE(mode="straight") {%bias_VSS_4 %bias_VSS_6};
*   &VSS @WIRE(mode="straight") {#R3::n %bias_VSS_6};
*   &VSS @WIRE(mode="straight") {#Madn::s %bias_VSS_8};
*   %bias_VBN2_1 = (8,-21);
*   &VBN2 @WIRE(mode="straight") {#Iref::n %bias_VBN2_1};
*   &VBN2 @WIRE(mode="straight") {%bias_VBN2_1 #Rbn::p};
*   %bias_VBN1_1 = (8,-45);
*   %bias_VBN1_2 = (8,-50);
*   $JUNCTION @ATTACH %bias_VBN1_2 => @PLACE(8,-50);
*   %bias_VBN1_5 = (12.5,-50);
*   %bias_VBN1_6 = (12.5,-54);
*   %bias_VBN1_7 = (31.2,-54);
*   %bias_VBN1_10 = (84,-42);
*   &VBN1 @WIRE(mode="straight") {#Rbn::n %bias_VBN1_1};
*   &VBN1 @WIRE(mode="straight") {%bias_VBN1_1 %bias_VBN1_2};
*   &VBN1 @WIRE(mode="straight") {%bias_VBN1_2 #Mbn::d};
*   &VBN1 @WIRE(mode="straight") {%bias_VBN1_2 %bias_VBN1_5};
*   &VBN1 @WIRE(mode="straight") {#Mbn::g %bias_VBN1_6};
*   &VBN1 @WIRE(mode="straight") {%bias_VBN1_5 %bias_VBN1_6};
*   &VBN1 @WIRE(mode="straight") {%bias_VBN1_7 #Mbc::g};
*   &VBN1 @WIRE(mode="straight") {#Madp::d %bias_VBN1_10};
*   %bias_VBP1_0 = (31.5,-10);
*   %bias_VBP1_1 = (31.5,-14);
*   %bias_VBP1_4 = (36,-14);
*   $JUNCTION @ATTACH %bias_VBP1_4 => @PLACE(36,-14);
*   %bias_VBP1_5 = (36,-20);
*   %bias_VBP1_7 = (110,-22);
*   &VBP1 @WIRE(mode="straight") {%bias_VBP1_0 %bias_VBP1_1};
*   &VBP1 @WIRE(mode="straight") {%bias_VBP1_0 #Mbp::g};
*   &VBP1 @WIRE(mode="straight") {%bias_VBP1_1 %bias_VBP1_4};
*   &VBP1 @WIRE(mode="straight") {#Mbp::d %bias_VBP1_4};
*   &VBP1 @WIRE(mode="straight") {%bias_VBP1_4 %bias_VBP1_5};
*   &VBP1 @WIRE(mode="straight") {%bias_VBP1_5 #Rbp::p};
*   &VBP1 @WIRE(mode="straight") {%bias_VBP1_7 #Madn::d};
*   %bias_VBP2_1 = (36,-43);
*   &VBP2 @WIRE(mode="straight") {#Rbp::n %bias_VBP2_1};
*   &VBP2 @WIRE(mode="straight") {%bias_VBP2_1 #Mbc::d};
*   %bias_VOCREF_1 = (62,-32);
*   %bias_VOCREF_3 = (79.2,-32);
*   %bias_VOCREF_5 = (105.2,-32);
*   &VOCREF @WIRE(mode="straight") {#R2::n %bias_VOCREF_1};
*   &VOCREF @WIRE(mode="straight") {%bias_VOCREF_1 #R3::p};
*   &VOCREF @WIRE(mode="straight") {%bias_VOCREF_3 #Madp::g};
*   &VOCREF @WIRE(mode="straight") {%bias_VOCREF_5 #Madn::g};
*   (35,0.6) @TEXT("VDD",size=1.05,halign="middle");
*   (35,-65.4) @TEXT("VSS",size=1.05,halign="middle");
*   (30.95,-54.25) @TEXT("VBN1",size=1.05,halign="end");
*   (8.8,-20.35) @TEXT("VBN2",size=1.05,halign="start");
*   (8.8,-44.35) @TEXT("VBN1",size=1.05,halign="start");
*   (36.8,-19.35) @TEXT("VBP1",size=1.05,halign="start");
*   (36.8,-42.35) @TEXT("VBP2",size=1.05,halign="start");
*   (62.8,-31.35) @TEXT("VOCREF",size=1.05,halign="start");
*   (78.95,-32.25) @TEXT("VOCREF",size=1.05,halign="end");
*   (84.5,-21.5) @TEXT("VDD",size=1.05,halign="start");
*   (84.5,-41.5) @TEXT("VBN1",size=1.05,halign="start");
*   (104.95,-32.25) @TEXT("VOCREF",size=1.05,halign="end");
*   (110.5,-41.5) @TEXT("VSS",size=1.05,halign="start");
*   (110.5,-21.5) @TEXT("VBP1",size=1.05,halign="start");
*   (130,7) @TEXT("PMOS input and parallel PMOS tails",size=2.2,halign="start");
*   #M11 @SET-SYMBOL $PMOS;
*   #M11 @PLACE(149,-11) => @ORIENT("R0");
*   #M64 @SET-SYMBOL $PMOS;
*   #M64 @PLACE(179,-11) => @ORIENT("MY");
*   #Rtailp @PLACE(164,-29) => @ORIENT("R0");
*   #M12 @SET-SYMBOL $PMOS;
*   #M12 @PLACE(138,-49) => @ORIENT("R0");
*   #MPbal @SET-SYMBOL $PMOS;
*   #MPbal @PLACE(164,-49) => @ORIENT("R0");
*   #M13 @SET-SYMBOL $PMOS;
*   #M13 @PLACE(190,-49) => @ORIENT("MY");
*   #Rbal0 @PLACE(150,-66) => @ORIENT("R270");
*   #Rbal1 @PLACE(178,-66) => @ORIENT("R90");
*   %p_VBP1_0 = (144.2,-11);
*   &VBP1 @WIRE(mode="straight") {%p_VBP1_0 #M11::g};
*   %p_VCMFB_1 = (183.8,-11);
*   &VCMFB @WIRE(mode="straight") {#M64::g %p_VCMFB_1};
*   %p_VDD_0 = (149,-1);
*   %p_VDD_2 = (164,-1);
*   %p_VDD_3 = (179,-1);
*   &VDD @WIRE(mode="straight") {%p_VDD_0 #M11::s};
*   &VDD @WIRE(mode="straight") {%p_VDD_0 %p_VDD_2};
*   &VDD @WIRE(mode="straight") {%p_VDD_2 %p_VDD_3};
*   &VDD @WIRE(mode="straight") {%p_VDD_3 #M64::s};
*   %p_ptsrc_1 = (149,-22);
*   %p_ptsrc_2 = (164,-22);
*   $JUNCTION @ATTACH %p_ptsrc_2 => @PLACE(164,-22);
*   %p_ptsrc_4 = (175,-22);
*   %p_ptsrc_6 = (179,-22);
*   &ptsrc @WIRE(mode="straight") {#M11::d %p_ptsrc_1};
*   &ptsrc @WIRE(mode="straight") {%p_ptsrc_1 %p_ptsrc_2};
*   &ptsrc @WIRE(mode="straight") {%p_ptsrc_2 #Rtailp::p};
*   &ptsrc @WIRE(mode="straight") {%p_ptsrc_2 %p_ptsrc_4};
*   &ptsrc @WIRE(mode="straight") {%p_ptsrc_4 %p_ptsrc_6};
*   &ptsrc @WIRE(mode="straight") {#M64::d %p_ptsrc_6};
*   %p_net11_0 = (138,-39);
*   %p_net11_3 = (164,-39);
*   $JUNCTION @ATTACH %p_net11_3 => @PLACE(164,-39);
*   %p_net11_5 = (169,-39);
*   %p_net11_6 = (190,-39);
*   &net11 @WIRE(mode="straight") {%p_net11_0 #M12::s};
*   &net11 @WIRE(mode="straight") {%p_net11_0 %p_net11_3};
*   &net11 @WIRE(mode="straight") {#Rtailp::n %p_net11_3};
*   &net11 @WIRE(mode="straight") {%p_net11_3 #MPbal::s};
*   &net11 @WIRE(mode="straight") {%p_net11_3 %p_net11_5};
*   &net11 @WIRE(mode="straight") {%p_net11_5 %p_net11_6};
*   &net11 @WIRE(mode="straight") {%p_net11_6 #M13::s};
*   %p_VIP_0 = (133.2,-49);
*   &VIP @WIRE(mode="straight") {%p_VIP_0 #M12::g};
*   %p_VOCREF_0 = (159.2,-49);
*   &VOCREF @WIRE(mode="straight") {%p_VOCREF_0 #MPbal::g};
*   %p_VIN_1 = (194.8,-49);
*   &VIN @WIRE(mode="straight") {#M13::g %p_VIN_1};
*   %p_pdiv_2 = (164,-66);
*   $JUNCTION @ATTACH %p_pdiv_2 => @PLACE(164,-66);
*   &pdiv @WIRE(mode="straight") {#Rbal0::p %p_pdiv_2};
*   &pdiv @WIRE(mode="straight") {#MPbal::d %p_pdiv_2};
*   &pdiv @WIRE(mode="straight") {%p_pdiv_2 #Rbal1::p};
*   %p_net1_1 = (138,-66);
*   &net1 @WIRE(mode="straight") {#M12::d %p_net1_1};
*   &net1 @WIRE(mode="straight") {%p_net1_1 #Rbal0::n};
*   %p_net3_2 = (190,-66);
*   &net3 @WIRE(mode="straight") {#Rbal1::n %p_net3_2};
*   &net3 @WIRE(mode="straight") {#M13::d %p_net3_2};
*   (143.95,-11.25) @TEXT("VBP1",size=1.05,halign="end");
*   (184.05,-11.25) @TEXT("VCMFB",size=1.05,halign="start");
*   (164,-0.4) @TEXT("VDD",size=1.05,halign="middle");
*   (175.8,-21.35) @TEXT("ptsrc",size=1.05,halign="start");
*   (132.95,-49.25) @TEXT("VIP",size=1.05,halign="end");
*   (158.95,-49.25) @TEXT("VOCREF",size=1.05,halign="end");
*   (195.05,-49.25) @TEXT("VIN",size=1.05,halign="start");
*   (169.8,-38.35) @TEXT("net11",size=1.05,halign="start");
*   (138.8,-68) @TEXT("net1",size=1.05,halign="start");
*   (190.8,-68) @TEXT("net3",size=1.05,halign="start");
*   (211,7) @TEXT("Folded cascodes",size=2.2,halign="start");
*   #M7 @SET-SYMBOL $PMOS;
*   #M7 @PLACE(221,-10) => @ORIENT("R0");
*   #M5 @SET-SYMBOL $PMOS;
*   #M5 @PLACE(221,-28) => @ORIENT("R0");
*   #M1 @SET-SYMBOL $NMOS;
*   #M1 @PLACE(221,-51) => @ORIENT("R0");
*   #M9 @SET-SYMBOL $NMOS;
*   #M9 @PLACE(221,-71) => @ORIENT("R0");
*   #M6 @SET-SYMBOL $PMOS;
*   #M6 @PLACE(264,-10) => @ORIENT("MY");
*   #M4 @SET-SYMBOL $PMOS;
*   #M4 @PLACE(264,-28) => @ORIENT("MY");
*   #M10 @SET-SYMBOL $NMOS;
*   #M10 @PLACE(264,-51) => @ORIENT("MY");
*   #M8 @SET-SYMBOL $NMOS;
*   #M8 @PLACE(264,-71) => @ORIENT("MY");
*   %fold_VBP1_0 = (216.2,-10);
*   %fold_VBP1_3 = (268.8,-10);
*   &VBP1 @WIRE(mode="straight") {%fold_VBP1_0 #M7::g};
*   &VBP1 @WIRE(mode="straight") {#M6::g %fold_VBP1_3};
*   %fold_VBP2_0 = (216.2,-28);
*   %fold_VBP2_3 = (268.8,-28);
*   &VBP2 @WIRE(mode="straight") {%fold_VBP2_0 #M5::g};
*   &VBP2 @WIRE(mode="straight") {#M4::g %fold_VBP2_3};
*   %fold_VBN2_0 = (216.2,-51);
*   %fold_VBN2_3 = (268.8,-51);
*   &VBN2 @WIRE(mode="straight") {%fold_VBN2_0 #M1::g};
*   &VBN2 @WIRE(mode="straight") {#M10::g %fold_VBN2_3};
*   %fold_VBN1_0 = (216.2,-71);
*   %fold_VBN1_3 = (268.8,-71);
*   &VBN1 @WIRE(mode="straight") {%fold_VBN1_0 #M9::g};
*   &VBN1 @WIRE(mode="straight") {#M8::g %fold_VBN1_3};
*   %fold_net8_1 = (221,-19);
*   &net8 @WIRE(mode="straight") {#M7::d %fold_net8_1};
*   &net8 @WIRE(mode="straight") {%fold_net8_1 #M5::s};
*   %fold_VON1_1 = (221,-39);
*   &VON1 @WIRE(mode="straight") {#M5::d %fold_VON1_1};
*   &VON1 @WIRE(mode="straight") {%fold_VON1_1 #M1::d};
*   %fold_net1_1 = (221,-61);
*   &net1 @WIRE(mode="straight") {#M1::s %fold_net1_1};
*   &net1 @WIRE(mode="straight") {%fold_net1_1 #M9::d};
*   %fold_net9_1 = (264,-19);
*   &net9 @WIRE(mode="straight") {#M6::d %fold_net9_1};
*   &net9 @WIRE(mode="straight") {%fold_net9_1 #M4::s};
*   %fold_VOP1_1 = (264,-39);
*   &VOP1 @WIRE(mode="straight") {#M4::d %fold_VOP1_1};
*   &VOP1 @WIRE(mode="straight") {%fold_VOP1_1 #M10::d};
*   %fold_net3_1 = (264,-61);
*   &net3 @WIRE(mode="straight") {#M10::s %fold_net3_1};
*   &net3 @WIRE(mode="straight") {%fold_net3_1 #M8::d};
*   %fold_VDD_0 = (221,-1);
*   %fold_VDD_2 = (242.5,-1);
*   %fold_VDD_3 = (264,-1);
*   &VDD @WIRE(mode="straight") {%fold_VDD_0 #M7::s};
*   &VDD @WIRE(mode="straight") {%fold_VDD_0 %fold_VDD_2};
*   &VDD @WIRE(mode="straight") {%fold_VDD_2 %fold_VDD_3};
*   &VDD @WIRE(mode="straight") {%fold_VDD_3 #M6::s};
*   %fold_VSS_1 = (221,-81);
*   %fold_VSS_2 = (242.5,-81);
*   %fold_VSS_4 = (264,-81);
*   &VSS @WIRE(mode="straight") {#M9::s %fold_VSS_1};
*   &VSS @WIRE(mode="straight") {%fold_VSS_1 %fold_VSS_2};
*   &VSS @WIRE(mode="straight") {%fold_VSS_2 %fold_VSS_4};
*   &VSS @WIRE(mode="straight") {#M8::s %fold_VSS_4};
*   (215.95,-10.25) @TEXT("VBP1",size=1.05,halign="end");
*   (215.95,-28.25) @TEXT("VBP2",size=1.05,halign="end");
*   (215.95,-51.25) @TEXT("VBN2",size=1.05,halign="end");
*   (215.95,-71.25) @TEXT("VBN1",size=1.05,halign="end");
*   (221.8,-18.35) @TEXT("net8",size=1.05,halign="start");
*   (221.8,-38.35) @TEXT("VON1",size=1.05,halign="start");
*   (221.8,-60.35) @TEXT("net1",size=1.05,halign="start");
*   (269.05,-10.25) @TEXT("VBP1",size=1.05,halign="start");
*   (269.05,-28.25) @TEXT("VBP2",size=1.05,halign="start");
*   (269.05,-51.25) @TEXT("VBN2",size=1.05,halign="start");
*   (269.05,-71.25) @TEXT("VBN1",size=1.05,halign="start");
*   (264.8,-18.35) @TEXT("net9",size=1.05,halign="start");
*   (264.8,-38.35) @TEXT("VOP1",size=1.05,halign="start");
*   (264.8,-60.35) @TEXT("net3",size=1.05,halign="start");
*   (242.5,-0.4) @TEXT("VDD",size=1.05,halign="middle");
*   (242.5,-80.4) @TEXT("VSS",size=1.05,halign="middle");
*   (287,7) @TEXT("NMOS input and parallel NMOS tails",size=2.2,halign="start");
*   #M72 @SET-SYMBOL $NMOS;
*   #M72 @PLACE(306,-71) => @ORIENT("R0");
*   #M65 @SET-SYMBOL $NMOS;
*   #M65 @PLACE(336,-71) => @ORIENT("MY");
*   #Rtailn @PLACE(321,-53) => @ORIENT("R180");
*   #M70 @SET-SYMBOL $NMOS;
*   #M70 @PLACE(295,-33) => @ORIENT("R0");
*   #MNbal @SET-SYMBOL $NMOS;
*   #MNbal @PLACE(321,-33) => @ORIENT("R0");
*   #M71 @SET-SYMBOL $NMOS;
*   #M71 @PLACE(347,-33) => @ORIENT("MY");
*   #Rbal2 @PLACE(307,-16) => @ORIENT("R270");
*   #Rbal3 @PLACE(335,-16) => @ORIENT("R90");
*   %n_VBN1_0 = (301.2,-71);
*   &VBN1 @WIRE(mode="straight") {%n_VBN1_0 #M72::g};
*   %n_VCMFB_1 = (340.8,-71);
*   &VCMFB @WIRE(mode="straight") {#M65::g %n_VCMFB_1};
*   %n_VSS_1 = (306,-81);
*   %n_VSS_2 = (321,-81);
*   %n_VSS_4 = (336,-81);
*   &VSS @WIRE(mode="straight") {#M72::s %n_VSS_1};
*   &VSS @WIRE(mode="straight") {%n_VSS_1 %n_VSS_2};
*   &VSS @WIRE(mode="straight") {%n_VSS_2 %n_VSS_4};
*   &VSS @WIRE(mode="straight") {#M65::s %n_VSS_4};
*   %n_ntsrc_0 = (306,-60);
*   %n_ntsrc_3 = (321,-60);
*   $JUNCTION @ATTACH %n_ntsrc_3 => @PLACE(321,-60);
*   %n_ntsrc_4 = (332,-60);
*   %n_ntsrc_5 = (336,-60);
*   &ntsrc @WIRE(mode="straight") {%n_ntsrc_0 #M72::d};
*   &ntsrc @WIRE(mode="straight") {%n_ntsrc_0 %n_ntsrc_3};
*   &ntsrc @WIRE(mode="straight") {#Rtailn::p %n_ntsrc_3};
*   &ntsrc @WIRE(mode="straight") {%n_ntsrc_3 %n_ntsrc_4};
*   &ntsrc @WIRE(mode="straight") {%n_ntsrc_4 %n_ntsrc_5};
*   &ntsrc @WIRE(mode="straight") {%n_ntsrc_5 #M65::d};
*   %n_ntail_1 = (295,-43);
*   %n_ntail_3 = (321,-43);
*   $JUNCTION @ATTACH %n_ntail_3 => @PLACE(321,-43);
*   %n_ntail_5 = (326,-43);
*   %n_ntail_7 = (347,-43);
*   &ntail @WIRE(mode="straight") {#M70::s %n_ntail_1};
*   &ntail @WIRE(mode="straight") {%n_ntail_1 %n_ntail_3};
*   &ntail @WIRE(mode="straight") {#MNbal::s %n_ntail_3};
*   &ntail @WIRE(mode="straight") {%n_ntail_3 #Rtailn::n};
*   &ntail @WIRE(mode="straight") {%n_ntail_3 %n_ntail_5};
*   &ntail @WIRE(mode="straight") {%n_ntail_5 %n_ntail_7};
*   &ntail @WIRE(mode="straight") {#M71::s %n_ntail_7};
*   %n_VIP_0 = (290.2,-33);
*   &VIP @WIRE(mode="straight") {%n_VIP_0 #M70::g};
*   %n_VOCREF_0 = (316.2,-33);
*   &VOCREF @WIRE(mode="straight") {%n_VOCREF_0 #MNbal::g};
*   %n_VIN_1 = (351.8,-33);
*   &VIN @WIRE(mode="straight") {#M71::g %n_VIN_1};
*   %n_ndiv_1 = (321,-16);
*   $JUNCTION @ATTACH %n_ndiv_1 => @PLACE(321,-16);
*   &ndiv @WIRE(mode="straight") {#Rbal2::p %n_ndiv_1};
*   &ndiv @WIRE(mode="straight") {%n_ndiv_1 #MNbal::d};
*   &ndiv @WIRE(mode="straight") {%n_ndiv_1 #Rbal3::p};
*   %n_net8_0 = (295,-16);
*   &net8 @WIRE(mode="straight") {%n_net8_0 #M70::d};
*   &net8 @WIRE(mode="straight") {%n_net8_0 #Rbal2::n};
*   %n_net9_1 = (347,-16);
*   &net9 @WIRE(mode="straight") {#Rbal3::n %n_net9_1};
*   &net9 @WIRE(mode="straight") {%n_net9_1 #M71::d};
*   (300.95,-71.25) @TEXT("VBN1",size=1.05,halign="end");
*   (341.05,-71.25) @TEXT("VCMFB",size=1.05,halign="start");
*   (321,-80.4) @TEXT("VSS",size=1.05,halign="middle");
*   (332.8,-59.35) @TEXT("ntsrc",size=1.05,halign="start");
*   (289.95,-33.25) @TEXT("VIP",size=1.05,halign="end");
*   (315.95,-33.25) @TEXT("VOCREF",size=1.05,halign="end");
*   (352.05,-33.25) @TEXT("VIN",size=1.05,halign="start");
*   (326.8,-42.35) @TEXT("ntail",size=1.05,halign="start");
*   (295.8,-14) @TEXT("net8",size=1.05,halign="start");
*   (347.8,-14) @TEXT("net9",size=1.05,halign="start");
*   (0,-99) @TEXT("Output average and the global error amplifier",size=2.2,halign="start");
*   #R0 @PLACE(7,-126) => @ORIENT("R0");
*   #R1 @PLACE(7,-155) => @ORIENT("R0");
*   #Cf0 @PLACE(22,-126) => @ORIENT("R0");
*   #Cf1 @PLACE(22,-155) => @ORIENT("R180");
*   #M62 @SET-SYMBOL $PMOS;
*   #M62 @PLACE(57,-118) => @ORIENT("MY");
*   #M63 @SET-SYMBOL $PMOS;
*   #M63 @PLACE(90,-118) => @ORIENT("R0");
*   #M46 @SET-SYMBOL $NMOS;
*   #M46 @PLACE(57,-143) => @ORIENT("R0");
*   #M45 @SET-SYMBOL $NMOS;
*   #M45 @PLACE(90,-143) => @ORIENT("MY");
*   #M59 @SET-SYMBOL $NMOS;
*   #M59 @PLACE(72,-167) => @ORIENT("R0");
*   #Rse46 @PLACE(57,-154) => @ORIENT("R0");
*   #Cse46 @PLACE(44,-154) => @ORIENT("R0");
*   #Rse45 @PLACE(90,-154) => @ORIENT("R0");
*   #Cse45 @PLACE(103,-154) => @ORIENT("R0");
*   %cm_VOP_0 = (7,-116);
*   %cm_VOP_2 = (14,-116);
*   %cm_VOP_3 = (22,-116);
*   &VOP @WIRE(mode="straight") {%cm_VOP_0 #R0::p};
*   &VOP @WIRE(mode="straight") {%cm_VOP_0 %cm_VOP_2};
*   &VOP @WIRE(mode="straight") {%cm_VOP_2 %cm_VOP_3};
*   &VOP @WIRE(mode="straight") {%cm_VOP_3 #Cf0::p};
*   %cm_VON_1 = (7,-164);
*   %cm_VON_2 = (14,-164);
*   %cm_VON_4 = (22,-164);
*   &VON @WIRE(mode="straight") {#R1::n %cm_VON_1};
*   &VON @WIRE(mode="straight") {%cm_VON_1 %cm_VON_2};
*   &VON @WIRE(mode="straight") {%cm_VON_2 %cm_VON_4};
*   &VON @WIRE(mode="straight") {#Cf1::p %cm_VON_4};
*   %cm_VOC_1 = (7,-141);
*   $JUNCTION @ATTACH %cm_VOC_1 => @PLACE(7,-141);
*   %cm_VOC_3 = (15,-141);
*   %cm_VOC_5 = (22,-141);
*   $JUNCTION @ATTACH %cm_VOC_5 => @PLACE(22,-141);
*   %cm_VOC_8 = (94.8,-143);
*   &VOC @WIRE(mode="straight") {#R0::n %cm_VOC_1};
*   &VOC @WIRE(mode="straight") {%cm_VOC_1 #R1::p};
*   &VOC @WIRE(mode="straight") {%cm_VOC_1 %cm_VOC_3};
*   &VOC @WIRE(mode="straight") {%cm_VOC_3 %cm_VOC_5};
*   &VOC @WIRE(mode="straight") {#Cf0::n %cm_VOC_5};
*   &VOC @WIRE(mode="straight") {%cm_VOC_5 #Cf1::n};
*   &VOC @WIRE(mode="straight") {#M45::g %cm_VOC_8};
*   %cm_VDD_0 = (57,-107);
*   %cm_VDD_2 = (73.5,-107);
*   %cm_VDD_3 = (90,-107);
*   &VDD @WIRE(mode="straight") {%cm_VDD_0 #M62::s};
*   &VDD @WIRE(mode="straight") {%cm_VDD_0 %cm_VDD_2};
*   &VDD @WIRE(mode="straight") {%cm_VDD_2 %cm_VDD_3};
*   &VDD @WIRE(mode="straight") {%cm_VDD_3 #M63::s};
*   %cm_net21_1 = (57,-122);
*   $JUNCTION @ATTACH %cm_net21_1 => @PLACE(57,-122);
*   %cm_net21_4 = (61.5,-118);
*   $JUNCTION @ATTACH %cm_net21_4 => @PLACE(61.5,-118);
*   %cm_net21_5 = (61.5,-122);
*   &net21 @WIRE(mode="straight") {#M62::d %cm_net21_1};
*   &net21 @WIRE(mode="straight") {%cm_net21_1 #M46::d};
*   &net21 @WIRE(mode="straight") {%cm_net21_1 %cm_net21_5};
*   &net21 @WIRE(mode="straight") {#M62::g %cm_net21_4};
*   &net21 @WIRE(mode="straight") {%cm_net21_4 %cm_net21_5};
*   &net21 @WIRE(mode="straight") {%cm_net21_4 #M63::g};
*   %cm_VCMFB_1 = (90,-131);
*   &VCMFB @WIRE(mode="straight") {#M63::d %cm_VCMFB_1};
*   &VCMFB @WIRE(mode="straight") {%cm_VCMFB_1 #M45::d};
*   %cm_VOCREF_0 = (52.2,-143);
*   &VOCREF @WIRE(mode="straight") {%cm_VOCREF_0 #M46::g};
*   %cm_VBN1_0 = (67.2,-167);
*   &VBN1 @WIRE(mode="straight") {%cm_VBN1_0 #M59::g};
*   %cm_sx46_0 = (44,-148);
*   %cm_sx46_3 = (57,-148);
*   $JUNCTION @ATTACH %cm_sx46_3 => @PLACE(57,-148);
*   &sx46 @WIRE(mode="straight") {%cm_sx46_0 #Cse46::p};
*   &sx46 @WIRE(mode="straight") {%cm_sx46_0 %cm_sx46_3};
*   &sx46 @WIRE(mode="straight") {#M46::s %cm_sx46_3};
*   &sx46 @WIRE(mode="straight") {%cm_sx46_3 #Rse46::p};
*   %cm_net23_1 = (44,-161);
*   %cm_net23_3 = (57,-161);
*   $JUNCTION @ATTACH %cm_net23_3 => @PLACE(57,-161);
*   %cm_net23_4 = (72,-161);
*   $JUNCTION @ATTACH %cm_net23_4 => @PLACE(72,-161);
*   %cm_net23_7 = (90,-161);
*   $JUNCTION @ATTACH %cm_net23_7 => @PLACE(90,-161);
*   %cm_net23_9 = (103,-161);
*   &net23 @WIRE(mode="straight") {#Cse46::n %cm_net23_1};
*   &net23 @WIRE(mode="straight") {%cm_net23_1 %cm_net23_3};
*   &net23 @WIRE(mode="straight") {#Rse46::n %cm_net23_3};
*   &net23 @WIRE(mode="straight") {%cm_net23_3 %cm_net23_4};
*   &net23 @WIRE(mode="straight") {%cm_net23_4 #M59::d};
*   &net23 @WIRE(mode="straight") {%cm_net23_4 %cm_net23_7};
*   &net23 @WIRE(mode="straight") {#Rse45::n %cm_net23_7};
*   &net23 @WIRE(mode="straight") {%cm_net23_7 %cm_net23_9};
*   &net23 @WIRE(mode="straight") {#Cse45::n %cm_net23_9};
*   %cm_sx45_1 = (90,-148);
*   $JUNCTION @ATTACH %cm_sx45_1 => @PLACE(90,-148);
*   %cm_sx45_3 = (103,-148);
*   &sx45 @WIRE(mode="straight") {#M45::s %cm_sx45_1};
*   &sx45 @WIRE(mode="straight") {%cm_sx45_1 #Rse45::p};
*   &sx45 @WIRE(mode="straight") {%cm_sx45_1 %cm_sx45_3};
*   &sx45 @WIRE(mode="straight") {%cm_sx45_3 #Cse45::p};
*   %cm_VSS_1 = (72,-175);
*   &VSS @WIRE(mode="straight") {#M59::s %cm_VSS_1};
*   (14.8,-115.35) @TEXT("VOP",size=1.05,halign="start");
*   (14.8,-163.35) @TEXT("VON",size=1.05,halign="start");
*   (15.8,-140.35) @TEXT("VOC",size=1.05,halign="start");
*   (73.5,-106.4) @TEXT("VDD",size=1.05,halign="middle");
*   (51.95,-143.25) @TEXT("VOCREF",size=1.05,halign="end");
*   (95.05,-143.25) @TEXT("VOC",size=1.05,halign="start");
*   (66.95,-167.25) @TEXT("VBN1",size=1.05,halign="end");
*   (72.5,-174.5) @TEXT("VSS",size=1.05,halign="start");
*   (90.8,-130.35) @TEXT("VCMFB",size=1.05,halign="start");
*   (141,-99) @TEXT("Pseudo-differential output branches",size=2.2,halign="start");
*   #M44 @SET-SYMBOL $PMOS_4TERM;
*   #M44 @PLACE(154,-127) => @ORIENT("R0");
*   #M36 @SET-SYMBOL $NMOS;
*   #M36 @PLACE(154,-160) => @ORIENT("R0");
*   #Moqn0 @SET-SYMBOL $NMOS;
*   #Moqn0 @PLACE(171,-160) => @ORIENT("MY");
*   #Rxs @PLACE(154,-185) => @ORIENT("R90");
*   #M43 @SET-SYMBOL $PMOS_4TERM;
*   #M43 @PLACE(214,-127) => @ORIENT("R0");
*   #M42 @SET-SYMBOL $NMOS;
*   #M42 @PLACE(214,-160) => @ORIENT("R0");
*   #Moqn1 @SET-SYMBOL $NMOS;
*   #Moqn1 @PLACE(231,-160) => @ORIENT("MY");
*   #Rxt @PLACE(214,-185) => @ORIENT("R90");
*   #Rshare @PLACE(184,-111) => @ORIENT("R0");
*   %out_VBN1_1 = (175.8,-160);
*   %out_VBN1_3 = (235.8,-160);
*   &VBN1 @WIRE(mode="straight") {#Moqn0::g %out_VBN1_1};
*   &VBN1 @WIRE(mode="straight") {#Moqn1::g %out_VBN1_3};
*   %out_VOP_1 = (154,-144);
*   $JUNCTION @ATTACH %out_VOP_1 => @PLACE(154,-144);
*   %out_VOP_3 = (171,-144);
*   &VOP @WIRE(mode="straight") {#M44::d %out_VOP_1};
*   &VOP @WIRE(mode="straight") {%out_VOP_1 #M36::d};
*   &VOP @WIRE(mode="straight") {%out_VOP_1 %out_VOP_3};
*   &VOP @WIRE(mode="straight") {%out_VOP_3 #Moqn0::d};
*   %out_VON1_0 = (146,-127);
*   %out_VON1_1 = (146,-137);
*   %out_VON1_2 = (146,-160);
*   %out_VON1_3 = (150.2,-185);
*   &VON1 @WIRE(mode="straight") {%out_VON1_0 %out_VON1_1};
*   &VON1 @WIRE(mode="straight") {%out_VON1_0 #M44::g};
*   &VON1 @WIRE(mode="straight") {%out_VON1_1 %out_VON1_2};
*   &VON1 @WIRE(mode="straight") {%out_VON1_2 #M36::g};
*   &VON1 @WIRE(mode="straight") {%out_VON1_3 #Rxs::p};
*   %out_VBP1_1 = (157.8,-185);
*   %out_VBP1_3 = (217.8,-185);
*   &VBP1 @WIRE(mode="straight") {#Rxs::n %out_VBP1_1};
*   &VBP1 @WIRE(mode="straight") {#Rxt::n %out_VBP1_3};
*   %out_VON_1 = (214,-144);
*   $JUNCTION @ATTACH %out_VON_1 => @PLACE(214,-144);
*   %out_VON_3 = (231,-144);
*   &VON @WIRE(mode="straight") {#M43::d %out_VON_1};
*   &VON @WIRE(mode="straight") {%out_VON_1 #M42::d};
*   &VON @WIRE(mode="straight") {%out_VON_1 %out_VON_3};
*   &VON @WIRE(mode="straight") {%out_VON_3 #Moqn1::d};
*   %out_VOP1_0 = (206,-127);
*   %out_VOP1_1 = (206,-137);
*   %out_VOP1_2 = (206,-160);
*   %out_VOP1_3 = (210.2,-185);
*   &VOP1 @WIRE(mode="straight") {%out_VOP1_0 %out_VOP1_1};
*   &VOP1 @WIRE(mode="straight") {%out_VOP1_0 #M43::g};
*   &VOP1 @WIRE(mode="straight") {%out_VOP1_1 %out_VOP1_2};
*   &VOP1 @WIRE(mode="straight") {%out_VOP1_2 #M42::g};
*   &VOP1 @WIRE(mode="straight") {%out_VOP1_3 #Rxt::p};
*   %out_spair_0 = (154,-119);
*   %out_spair_1 = (154,-123.5);
*   $JUNCTION @ATTACH %out_spair_1 => @PLACE(154,-123.5);
*   %out_spair_4 = (157.7,-123.5);
*   %out_spair_5 = (157.7,-127);
*   %out_spair_6 = (166,-119);
*   %out_spair_8 = (184,-119);
*   $JUNCTION @ATTACH %out_spair_8 => @PLACE(184,-119);
*   %out_spair_9 = (214,-119);
*   %out_spair_10 = (214,-123.5);
*   $JUNCTION @ATTACH %out_spair_10 => @PLACE(214,-123.5);
*   %out_spair_13 = (217.7,-123.5);
*   %out_spair_14 = (217.7,-127);
*   &spair @WIRE(mode="straight") {%out_spair_0 %out_spair_1};
*   &spair @WIRE(mode="straight") {%out_spair_0 %out_spair_6};
*   &spair @WIRE(mode="straight") {%out_spair_1 #M44::s};
*   &spair @WIRE(mode="straight") {%out_spair_1 %out_spair_4};
*   &spair @WIRE(mode="straight") {#M44::b %out_spair_5};
*   &spair @WIRE(mode="straight") {%out_spair_4 %out_spair_5};
*   &spair @WIRE(mode="straight") {%out_spair_6 %out_spair_8};
*   &spair @WIRE(mode="straight") {#Rshare::n %out_spair_8};
*   &spair @WIRE(mode="straight") {%out_spair_8 %out_spair_9};
*   &spair @WIRE(mode="straight") {%out_spair_9 %out_spair_10};
*   &spair @WIRE(mode="straight") {%out_spair_10 #M43::s};
*   &spair @WIRE(mode="straight") {%out_spair_10 %out_spair_13};
*   &spair @WIRE(mode="straight") {#M43::b %out_spair_14};
*   &spair @WIRE(mode="straight") {%out_spair_13 %out_spair_14};
*   %out_VDD_0 = (184,-103);
*   &VDD @WIRE(mode="straight") {%out_VDD_0 #Rshare::p};
*   %out_VSS_1 = (154,-170);
*   %out_VSS_3 = (171,-170);
*   $JUNCTION @ATTACH %out_VSS_3 => @PLACE(171,-170);
*   %out_VSS_4 = (192.5,-170);
*   %out_VSS_6 = (214,-170);
*   $JUNCTION @ATTACH %out_VSS_6 => @PLACE(214,-170);
*   %out_VSS_8 = (231,-170);
*   &VSS @WIRE(mode="straight") {#M36::s %out_VSS_1};
*   &VSS @WIRE(mode="straight") {%out_VSS_1 %out_VSS_3};
*   &VSS @WIRE(mode="straight") {#Moqn0::s %out_VSS_3};
*   &VSS @WIRE(mode="straight") {%out_VSS_3 %out_VSS_4};
*   &VSS @WIRE(mode="straight") {%out_VSS_4 %out_VSS_6};
*   &VSS @WIRE(mode="straight") {#M42::s %out_VSS_6};
*   &VSS @WIRE(mode="straight") {%out_VSS_6 %out_VSS_8};
*   &VSS @WIRE(mode="straight") {#Moqn1::s %out_VSS_8};
*   (176.05,-160.25) @TEXT("VBN1",size=1.05,halign="start");
*   (154.8,-143.35) @TEXT("VOP",size=1.05,halign="start");
*   (145.5,-136.6) @TEXT("VON1",size=1.05,halign="end");
*   (149.95,-185.25) @TEXT("VON1",size=1.05,halign="end");
*   (158.05,-185.25) @TEXT("VBP1",size=1.05,halign="start");
*   (236.05,-160.25) @TEXT("VBN1",size=1.05,halign="start");
*   (214.8,-143.35) @TEXT("VON",size=1.05,halign="start");
*   (205.5,-136.6) @TEXT("VOP1",size=1.05,halign="end");
*   (209.95,-185.25) @TEXT("VOP1",size=1.05,halign="end");
*   (218.05,-185.25) @TEXT("VBP1",size=1.05,halign="start");
*   (184.5,-102.5) @TEXT("VDD",size=1.05,halign="start");
*   (166.8,-118.2) @TEXT("spair",size=1.05,halign="start");
*   (192.5,-169.4) @TEXT("VSS",size=1.05,halign="middle");
*   (284,-99) @TEXT("Differential and common-mode compensation",size=2.2,halign="start");
*   #C0 @PLACE(306,-115) => @ORIENT("R90");
*   #Rz0 @PLACE(324,-115) => @ORIENT("R90");
*   #C2 @PLACE(306,-127) => @ORIENT("R90");
*   #Rz2 @PLACE(324,-127) => @ORIENT("R90");
*   #C4 @PLACE(306,-139) => @ORIENT("R90");
*   #Rz4 @PLACE(324,-139) => @ORIENT("R90");
*   #C5 @PLACE(306,-151) => @ORIENT("R90");
*   #Rz5 @PLACE(324,-151) => @ORIENT("R90");
*   #C6 @PLACE(306,-163) => @ORIENT("R90");
*   #Rz6 @PLACE(324,-163) => @ORIENT("R90");
*   #C7 @PLACE(306,-175) => @ORIENT("R90");
*   #Rz7 @PLACE(324,-175) => @ORIENT("R90");
*   #Cservo @PLACE(306,-187) => @ORIENT("R90");
*   #Rservo @PLACE(324,-187) => @ORIENT("R90");
*   #Cphase @PLACE(306,-199) => @ORIENT("R90");
*   #Rphase @PLACE(324,-199) => @ORIENT("R90");
*   #Cshare @PLACE(306,-211) => @ORIENT("R90");
*   #Rfeed @PLACE(324,-211) => @ORIENT("R90");
*   %rc_VON1_0 = (302.2,-115);
*   &VON1 @WIRE(mode="straight") {%rc_VON1_0 #C0::p};
*   &z0 @WIRE(mode="straight") {#C0::n #Rz0::p};
*   %rc_VOP_3 = (327.8,-115);
*   %rc_VOP_4 = (327.8,-139);
*   %rc_VOP_5 = (327.8,-163);
*   &VOP @WIRE(mode="straight") {#Rz0::n %rc_VOP_3};
*   &VOP @WIRE(mode="straight") {#Rz4::n %rc_VOP_4};
*   &VOP @WIRE(mode="straight") {#Rz6::n %rc_VOP_5};
*   %rc_VOP1_0 = (302.2,-127);
*   &VOP1 @WIRE(mode="straight") {%rc_VOP1_0 #C2::p};
*   &z2 @WIRE(mode="straight") {#C2::n #Rz2::p};
*   %rc_VON_3 = (327.8,-127);
*   %rc_VON_4 = (327.8,-151);
*   %rc_VON_5 = (327.8,-175);
*   &VON @WIRE(mode="straight") {#Rz2::n %rc_VON_3};
*   &VON @WIRE(mode="straight") {#Rz5::n %rc_VON_4};
*   &VON @WIRE(mode="straight") {#Rz7::n %rc_VON_5};
*   %rc_net8_0 = (302.2,-139);
*   &net8 @WIRE(mode="straight") {%rc_net8_0 #C4::p};
*   &z4 @WIRE(mode="straight") {#C4::n #Rz4::p};
*   %rc_net9_0 = (302.2,-151);
*   &net9 @WIRE(mode="straight") {%rc_net9_0 #C5::p};
*   &z5 @WIRE(mode="straight") {#C5::n #Rz5::p};
*   %rc_net1_0 = (302.2,-163);
*   &net1 @WIRE(mode="straight") {%rc_net1_0 #C6::p};
*   &z6 @WIRE(mode="straight") {#C6::n #Rz6::p};
*   %rc_net3_0 = (302.2,-175);
*   &net3 @WIRE(mode="straight") {%rc_net3_0 #C7::p};
*   &z7 @WIRE(mode="straight") {#C7::n #Rz7::p};
*   %rc_VCMFB_0 = (302.2,-187);
*   %rc_VCMFB_1 = (302.2,-199);
*   %rc_VCMFB_5 = (327.8,-211);
*   &VCMFB @WIRE(mode="straight") {%rc_VCMFB_0 #Cservo::p};
*   &VCMFB @WIRE(mode="straight") {%rc_VCMFB_1 #Cphase::p};
*   &VCMFB @WIRE(mode="straight") {#Rfeed::n %rc_VCMFB_5};
*   &cmlag @WIRE(mode="straight") {#Cservo::n #Rservo::p};
*   %rc_VSS_1 = (327.8,-187);
*   &VSS @WIRE(mode="straight") {#Rservo::n %rc_VSS_1};
*   &phaseaux @WIRE(mode="straight") {#Cphase::n #Rphase::p};
*   %rc_VOCREF_1 = (327.8,-199);
*   &VOCREF @WIRE(mode="straight") {#Rphase::n %rc_VOCREF_1};
*   %rc_spair_0 = (302.2,-211);
*   &spair @WIRE(mode="straight") {%rc_spair_0 #Cshare::p};
*   &fcouple @WIRE(mode="straight") {#Cshare::n #Rfeed::p};
*   (301.95,-115.25) @TEXT("VON1",size=1.05,halign="end");
*   (328.05,-115.25) @TEXT("VOP",size=1.05,halign="start");
*   (301.95,-127.25) @TEXT("VOP1",size=1.05,halign="end");
*   (328.05,-127.25) @TEXT("VON",size=1.05,halign="start");
*   (301.95,-139.25) @TEXT("net8",size=1.05,halign="end");
*   (328.05,-139.25) @TEXT("VOP",size=1.05,halign="start");
*   (301.95,-151.25) @TEXT("net9",size=1.05,halign="end");
*   (328.05,-151.25) @TEXT("VON",size=1.05,halign="start");
*   (301.95,-163.25) @TEXT("net1",size=1.05,halign="end");
*   (328.05,-163.25) @TEXT("VOP",size=1.05,halign="start");
*   (301.95,-175.25) @TEXT("net3",size=1.05,halign="end");
*   (328.05,-175.25) @TEXT("VON",size=1.05,halign="start");
*   (301.95,-187.25) @TEXT("VCMFB",size=1.05,halign="end");
*   (328.05,-187.25) @TEXT("VSS",size=1.05,halign="start");
*   (301.95,-199.25) @TEXT("VCMFB",size=1.05,halign="end");
*   (328.05,-199.25) @TEXT("VOCREF",size=1.05,halign="start");
*   (301.95,-211.25) @TEXT("spair",size=1.05,halign="end");
*   (328.05,-211.25) @TEXT("VCMFB",size=1.05,halign="start");
* }
.ends OTA
.end
