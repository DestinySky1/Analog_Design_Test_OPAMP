* 180 nm. Electrical simulations load the supplied BSIM3 card.
* @RNL(type="header") { @VERSION("0.4"); @USE-PACKAGE(name="rnl-std-all", version="0.4"); }
.subckt input_shift VBN1 VDD VIN VIP VOC VSS vi_lo_n vi_lo_p
M65 VDD VIP vi_lo_p VSS nch W=29.29u L=0.18u
M66 VDD VIN vi_lo_n VSS nch W=29.29u L=0.18u
M67 vi_lo_p vtrack VSS VSS nch W=96.97u L=0.3u
M68 vi_lo_n vtrack VSS VSS nch W=96.97u L=0.3u
Rtrack vtrack VBN1 550K
Ctrack VOC vtrack 70f
* @RNL {
*   &VDD @ADD-TO $SUPPLY_NET_SET;
*   &VSS @ADD-TO $GROUND_NET_SET;
*   {#M65 #M66 #M67 #M68} @SET-SYMBOL $NMOS;
*   #M65 @PLACE(0,18) => @ORIENT("R0");
*   #M67 @PLACE(0,0) => @ORIENT("R0");
*   #M66 @PLACE(26,18) => @ORIENT("MY");
*   #M68 @PLACE(26,0) => @ORIENT("MY");
*   #Rtrack @PLACE(48,0) => @ORIENT("R0");
*   #Ctrack @PLACE(48,18) => @ORIENT("R0");
*   %nets = # @SELECT-NET;
*   %nets @ROUTE-NET;
*   &VBN1 @UNROUTE-NET(priority="high");
*   &VIN @UNROUTE-NET(priority="high");
*   &VIP @UNROUTE-NET(priority="high");
*   &vi_lo_n @UNROUTE-NET(priority="high");
*   &vi_lo_p @UNROUTE-NET(priority="high");
*   $PORT_LIST @ATTACH;
* }
* @RNL(type="generated", priority="high", author="rnl-solver 0.1", hash="sig2:91994ae0ce6945a2.bccd65af4b201c74", numbering="196c805fa429abbc") {
*   %ground_stub_M67_s = $GROUND_STUB @ATTACH(gap=3) #M67::s;
*   %ground_stub_M68_s = $GROUND_STUB @ATTACH(gap=3) #M68::s;
*   %supply_stub_M65_d = $SUPPLY_STUB @ATTACH(gap=3) #M65::d;
*   %supply_stub_M66_d = $SUPPLY_STUB @ATTACH(gap=3) #M66::d;
*   %net_label_stub_Rtrack_n = $NET_LABEL_STUB @ATTACH #Rtrack::n;
*   %net_label_stub_M66_g = $NET_LABEL_STUB @ATTACH #M66::g;
*   %net_label_stub_M65_g = $NET_LABEL_STUB @ATTACH #M65::g;
*   %net_label_stub_Ctrack_p = $NET_LABEL_STUB @ATTACH #Ctrack::p;
*   %net_label_stub_M66_s = $NET_LABEL_STUB @ATTACH #M66::s;
*   %net_label_stub_M68_d = $NET_LABEL_STUB @ATTACH #M68::d;
*   %net_label_stub_M65_s = $NET_LABEL_STUB @ATTACH #M65::s;
*   %net_label_stub_M67_d = $NET_LABEL_STUB @ATTACH #M67::d;
*   %io_port_VBN1 = $IO_PORT @ATTACH &VBN1;
*   %io_port_VDD = $IO_PORT @ATTACH &VDD;
*   %io_port_VIN = $IO_PORT @ATTACH &VIN;
*   %io_port_VIP = $IO_PORT @ATTACH &VIP;
*   %io_port_VOC = $IO_PORT @ATTACH &VOC;
*   %io_port_VSS = $IO_PORT @ATTACH &VSS;
*   %io_port_vi_lo_n = $IO_PORT @ATTACH &vi_lo_n;
*   %io_port_vi_lo_p = $IO_PORT @ATTACH &vi_lo_p;
*   %rt1 = (48, 4);
*   %rt2 = (48, 5);
*   #M65 @PLACE(0, 18) => @ORIENT("R0");
*   #M66 @PLACE(26, 18) => @ORIENT("MY");
*   #M67 @PLACE(0, 0) => @ORIENT("R0");
*   #M68 @PLACE(26, 0) => @ORIENT("MY");
*   #Rtrack @PLACE(48, 0) => @ORIENT("R0");
*   #Ctrack @PLACE(48, 18) => @ORIENT("R0");
*   %#1 @PLACE(-6, -18.73);
*   %ground_stub_M67_s @PLACE(0, 0);
*   %ground_stub_M67_s::g @PLACE(0, -4) => @ORIENT("R0");
*   %ground_stub_M68_s @PLACE(0, 0);
*   %ground_stub_M68_s::g @PLACE(26, -4) => @ORIENT("R0");
*   %supply_stub_M65_d @PLACE(0, 0);
*   %supply_stub_M65_d::s @PLACE(0, 22) => @ORIENT("R0");
*   %supply_stub_M66_d @PLACE(0, 0);
*   %supply_stub_M66_d::s @PLACE(26, 22) => @ORIENT("R0");
*   %net_label_stub_Rtrack_n @PLACE(0, 0);
*   %net_label_stub_Rtrack_n::l @PLACE(48, -2) => @ORIENT("R90");
*   %net_label_stub_M66_g @PLACE(0, 0);
*   %net_label_stub_M66_g::l @PLACE(29, 18) => @ORIENT("R180");
*   %net_label_stub_M65_g @PLACE(0, 0);
*   %net_label_stub_M65_g::l @PLACE(-3, 18) => @ORIENT("R0");
*   %net_label_stub_Ctrack_p @PLACE(0, 0);
*   %net_label_stub_Ctrack_p::l @PLACE(48, 20) => @ORIENT("R270");
*   %net_label_stub_M66_s @PLACE(0, 0);
*   %net_label_stub_M66_s::l @PLACE(26, 16) => @ORIENT("R90");
*   %net_label_stub_M68_d @PLACE(0, 0);
*   %net_label_stub_M68_d::l @PLACE(26, 2) => @ORIENT("R270");
*   %net_label_stub_M65_s @PLACE(0, 0);
*   %net_label_stub_M65_s::l @PLACE(0, 16) => @ORIENT("R90");
*   %net_label_stub_M67_d @PLACE(0, 0);
*   %net_label_stub_M67_d::l @PLACE(0, 2) => @ORIENT("R270");
*   %io_port_VBN1 @PLACE(-6, 16) => @ORIENT("R0");
*   %io_port_VDD @PLACE(-6, 12) => @ORIENT("R0");
*   %io_port_VIN @PLACE(-6, 8) => @ORIENT("R0");
*   %io_port_VIP @PLACE(-6, 0) => @ORIENT("R0");
*   %io_port_VOC @PLACE(-6, -4) => @ORIENT("R0");
*   %io_port_VSS @PLACE(-6, -8) => @ORIENT("R0");
*   %io_port_vi_lo_n @PLACE(-6, -12) => @ORIENT("R0");
*   %io_port_vi_lo_p @PLACE(-6, -16) => @ORIENT("R0");
*   &vtrack @WIRE(mode="straight") {#M67::g (-4, 0) (-4, 5) %rt2};
*   &vtrack @WIRE(mode="straight") {#M68::g (30, 0) (30, 4) %rt1};
*   &vtrack @WIRE(mode="straight") {#Rtrack::p %rt1};
*   &vtrack @WIRE(mode="straight") {%rt1 %rt2};
*   &vtrack @WIRE(mode="straight") {%rt2 #Ctrack::n};
*   $JUNCTION @ATTACH %rt1 => @PLACE(48, 4);
*   $JUNCTION @ATTACH %rt2 => @PLACE(48, 5)
* }
.ends input_shift

.subckt folded_stage VBN1 VBN2 VBP1 VBP2 VCMFB VDD VON1 VOP1 VSS net8 net9 vi_lo_n vi_lo_p
M1 VON1 VBN2 net1 VSS nch W=18.17u L=0.3u
M4 VOP1 VBP2 net9 VDD pch W=17.26u L=0.3u
M5 VON1 VBP2 net8 VDD pch W=17.26u L=0.3u
M6 net9 VBP1 VDD VDD pch W=43.16u L=0.3u
M7 net8 VBP1 VDD VDD pch W=43.16u L=0.3u
M8 net3 VBN1 VSS VSS nch W=121.39u L=0.42u
M9 net1 VBN1 VSS VSS nch W=121.39u L=0.42u
M10 VOP1 VBN2 net3 VSS nch W=18.17u L=0.3u
M11 net11 VBP1 VDD VDD pch W=295.83u L=0.3u
M12 net1 vi_lo_p net11 VDD pch W=97.08u L=0.18u
M13 net3 vi_lo_n net11 VDD pch W=97.08u L=0.18u
M54 VON1 VBP1 VDD VDD pch W=17.01u L=0.42u
M58 VOP1 VBP1 VDD VDD pch W=17.01u L=0.42u
M64 net11 VCMFB VDD VDD pch W=52.34u L=0.3u
* @RNL {
*   &VDD @ADD-TO $SUPPLY_NET_SET;
*   &VSS @ADD-TO $GROUND_NET_SET;
*   {#M1 #M8 #M9 #M10} @SET-SYMBOL $NMOS;
*   {#M4 #M5 #M6 #M7 #M11 #M12 #M13 #M54 #M58 #M64} @SET-SYMBOL $PMOS;
*   #M11 @PLACE(0,38) => @ORIENT("R0");
*   #M64 @PLACE(20,38) => @ORIENT("R0");
*   #M13 @PLACE(0,20) => @ORIENT("R0");
*   #M12 @PLACE(20,20) => @ORIENT("MY");
*   #M7 @PLACE(48,38) => @ORIENT("R0");
*   #M5 @PLACE(48,20) => @ORIENT("R0");
*   #M1 @PLACE(48,0) => @ORIENT("R0");
*   #M9 @PLACE(48,-18) => @ORIENT("R0");
*   #M6 @PLACE(78,38) => @ORIENT("MY");
*   #M4 @PLACE(78,20) => @ORIENT("MY");
*   #M10 @PLACE(78,0) => @ORIENT("MY");
*   #M8 @PLACE(78,-18) => @ORIENT("MY");
*   #M54 @PLACE(36,20) => @ORIENT("R0");
*   #M58 @PLACE(90,20) => @ORIENT("MY");
*   %nets = # @SELECT-NET;
*   %nets @ROUTE-NET;
*   &VBN1 @UNROUTE-NET(priority="high");
*   &VBN2 @UNROUTE-NET(priority="high");
*   &VBP1 @UNROUTE-NET(priority="high");
*   &VBP2 @UNROUTE-NET(priority="high");
*   &VCMFB @UNROUTE-NET(priority="high");
*   &vi_lo_n @UNROUTE-NET(priority="high");
*   &vi_lo_p @UNROUTE-NET(priority="high");
*   $PORT_LIST @ATTACH;
* }
* @RNL(type="generated", priority="high", author="rnl-solver 0.1", hash="sig2:f91316d2f562f9c9.8440c1b7a6c3f040", numbering="46e4ab812f8b6046") {
*   %ground_stub_M8_s = $GROUND_STUB @ATTACH(gap=3) #M8::s;
*   %ground_stub_M9_s = $GROUND_STUB @ATTACH(gap=3) #M9::s;
*   %supply_stub_M6_s = $SUPPLY_STUB @ATTACH(gap=3) #M6::s;
*   %supply_stub_M7_s = $SUPPLY_STUB @ATTACH(gap=3) #M7::s;
*   %supply_stub_M11_s = $SUPPLY_STUB @ATTACH(gap=3) #M11::s;
*   %supply_stub_M54_s = $SUPPLY_STUB @ATTACH(gap=3) #M54::s;
*   %supply_stub_M58_s = $SUPPLY_STUB @ATTACH(gap=3) #M58::s;
*   %supply_stub_M64_s = $SUPPLY_STUB @ATTACH(gap=3) #M64::s;
*   %net_label_stub_M8_g = $NET_LABEL_STUB @ATTACH #M8::g;
*   %net_label_stub_M9_g = $NET_LABEL_STUB @ATTACH #M9::g;
*   %net_label_stub_M1_g = $NET_LABEL_STUB @ATTACH #M1::g;
*   %net_label_stub_M10_g = $NET_LABEL_STUB @ATTACH #M10::g;
*   %net_label_stub_M6_g = $NET_LABEL_STUB @ATTACH #M6::g;
*   %net_label_stub_M7_g = $NET_LABEL_STUB @ATTACH #M7::g;
*   %net_label_stub_M11_g = $NET_LABEL_STUB @ATTACH #M11::g;
*   %net_label_stub_M54_g = $NET_LABEL_STUB @ATTACH #M54::g;
*   %net_label_stub_M58_g = $NET_LABEL_STUB @ATTACH #M58::g;
*   %net_label_stub_M4_g = $NET_LABEL_STUB @ATTACH #M4::g;
*   %net_label_stub_M5_g = $NET_LABEL_STUB @ATTACH #M5::g;
*   %net_label_stub_M64_g = $NET_LABEL_STUB @ATTACH #M64::g;
*   %net_label_stub_M13_g = $NET_LABEL_STUB @ATTACH #M13::g;
*   %net_label_stub_M12_g = $NET_LABEL_STUB @ATTACH #M12::g;
*   %io_port_VBN1 = $IO_PORT @ATTACH &VBN1;
*   %io_port_VBN2 = $IO_PORT @ATTACH &VBN2;
*   %io_port_VBP1 = $IO_PORT @ATTACH &VBP1;
*   %io_port_VBP2 = $IO_PORT @ATTACH &VBP2;
*   %io_port_VCMFB = $IO_PORT @ATTACH &VCMFB;
*   %io_port_VDD = $IO_PORT @ATTACH &VDD;
*   %io_port_VON1 = $IO_PORT @ATTACH &VON1;
*   %io_port_VOP1 = $IO_PORT @ATTACH &VOP1;
*   %io_port_VSS = $IO_PORT @ATTACH &VSS;
*   %io_port_net8 = $IO_PORT @ATTACH &net8;
*   %io_port_net9 = $IO_PORT @ATTACH &net9;
*   %io_port_vi_lo_n = $IO_PORT @ATTACH &vi_lo_n;
*   %io_port_vi_lo_p = $IO_PORT @ATTACH &vi_lo_p;
*   %rt1 = (48, 7.4);
*   %rt2 = (48, 16);
*   %rt3 = (78, 4);
*   %rt4 = (78, 4);
*   %rt5 = (48, 29);
*   %rt6 = (78, 30);
*   %rt7 = (48, -4);
*   %rt8 = (78, -5);
*   %rt9 = (0, 29);
*   %rt10 = (20, 29);
*   #M1 @PLACE(48, 0) => @ORIENT("R0");
*   #M4 @PLACE(78, 20) => @ORIENT("MY");
*   #M5 @PLACE(48, 20) => @ORIENT("R0");
*   #M6 @PLACE(78, 38) => @ORIENT("MY");
*   #M7 @PLACE(48, 38) => @ORIENT("R0");
*   #M8 @PLACE(78, -18) => @ORIENT("MY");
*   #M9 @PLACE(48, -18) => @ORIENT("R0");
*   #M10 @PLACE(78, 0) => @ORIENT("MY");
*   #M11 @PLACE(0, 38) => @ORIENT("R0");
*   #M12 @PLACE(20, 20) => @ORIENT("MY");
*   #M13 @PLACE(0, 20) => @ORIENT("R0");
*   #M54 @PLACE(36, 20) => @ORIENT("R0");
*   #M58 @PLACE(90, 20) => @ORIENT("MY");
*   #M64 @PLACE(20, 38) => @ORIENT("R0");
*   %#1 @PLACE(-8, -21.7);
*   %ground_stub_M8_s @PLACE(-2, -21.7);
*   %ground_stub_M8_s::g @PLACE(78, -22) => @ORIENT("R0");
*   %ground_stub_M9_s @PLACE(-2, -21.7);
*   %ground_stub_M9_s::g @PLACE(48, -22) => @ORIENT("R0");
*   %supply_stub_M6_s @PLACE(-2, -21.7);
*   %supply_stub_M6_s::s @PLACE(78, 42) => @ORIENT("R0");
*   %supply_stub_M7_s @PLACE(-2, -21.7);
*   %supply_stub_M7_s::s @PLACE(48, 42) => @ORIENT("R0");
*   %supply_stub_M11_s @PLACE(-2, -21.7);
*   %supply_stub_M11_s::s @PLACE(0, 42) => @ORIENT("R0");
*   %supply_stub_M54_s @PLACE(-2, -21.7);
*   %supply_stub_M54_s::s @PLACE(36, 25) => @ORIENT("R0");
*   %supply_stub_M58_s @PLACE(-2, -21.7);
*   %supply_stub_M58_s::s @PLACE(90, 25) => @ORIENT("R0");
*   %supply_stub_M64_s @PLACE(-2, -21.7);
*   %supply_stub_M64_s::s @PLACE(20, 42) => @ORIENT("R0");
*   %net_label_stub_M8_g @PLACE(-2, -21.7);
*   %net_label_stub_M8_g::l @PLACE(81, -18) => @ORIENT("MY");
*   %net_label_stub_M9_g @PLACE(-2, -21.7);
*   %net_label_stub_M9_g::l @PLACE(45, -18) => @ORIENT("R0");
*   %net_label_stub_M1_g @PLACE(-2, -21.7);
*   %net_label_stub_M1_g::l @PLACE(45, 0) => @ORIENT("R0");
*   %net_label_stub_M10_g @PLACE(-2, -21.7);
*   %net_label_stub_M10_g::l @PLACE(81, 0) => @ORIENT("MY");
*   %net_label_stub_M6_g @PLACE(-2, -21.7);
*   %net_label_stub_M6_g::l @PLACE(81, 38) => @ORIENT("MY");
*   %net_label_stub_M7_g @PLACE(-2, -21.7);
*   %net_label_stub_M7_g::l @PLACE(45, 38) => @ORIENT("R0");
*   %net_label_stub_M11_g @PLACE(-2, -21.7);
*   %net_label_stub_M11_g::l @PLACE(-3, 38) => @ORIENT("R0");
*   %net_label_stub_M54_g @PLACE(-2, -21.7);
*   %net_label_stub_M54_g::l @PLACE(33, 20) => @ORIENT("R0");
*   %net_label_stub_M58_g @PLACE(-2, -21.7);
*   %net_label_stub_M58_g::l @PLACE(93, 20) => @ORIENT("MY");
*   %net_label_stub_M4_g @PLACE(-2, -21.7);
*   %net_label_stub_M4_g::l @PLACE(81, 20) => @ORIENT("MY");
*   %net_label_stub_M5_g @PLACE(-2, -21.7);
*   %net_label_stub_M5_g::l @PLACE(45, 20) => @ORIENT("R0");
*   %net_label_stub_M64_g @PLACE(-2, -21.7);
*   %net_label_stub_M64_g::l @PLACE(17, 38) => @ORIENT("R0");
*   %net_label_stub_M13_g @PLACE(-2, -21.7);
*   %net_label_stub_M13_g::l @PLACE(-3, 20) => @ORIENT("R0");
*   %net_label_stub_M12_g @PLACE(-2, -21.7);
*   %net_label_stub_M12_g::l @PLACE(23, 20) => @ORIENT("MY");
*   %io_port_VBN1 @PLACE(-8, 38) => @ORIENT("R0");
*   %io_port_VBN2 @PLACE(-8, 25) => @ORIENT("R0");
*   %io_port_VBP1 @PLACE(-8, 21) => @ORIENT("R0");
*   %io_port_VBP2 @PLACE(-8, 17.6) => @ORIENT("R0");
*   %io_port_VCMFB @PLACE(-8, 14.2) => @ORIENT("R0");
*   %io_port_VDD @PLACE(-8, 10.8) => @ORIENT("R0");
*   %io_port_VON1 @PLACE(-8, 7.4) => @ORIENT("R0");
*   %io_port_VOP1 @PLACE(-8, 4) => @ORIENT("R0");
*   %io_port_VSS @PLACE(-8, 0) => @ORIENT("R0");
*   %io_port_net8 @PLACE(-8, -6) => @ORIENT("R0");
*   %io_port_net9 @PLACE(-8, -10) => @ORIENT("R0");
*   %io_port_vi_lo_n @PLACE(-8, -14) => @ORIENT("R0");
*   %io_port_vi_lo_p @PLACE(-8, -18) => @ORIENT("R0");
*   &VON1 @WIRE(mode="straight") {%io_port_VON1::pin %rt1};
*   &VON1 @WIRE(mode="straight") {#M54::d (36, 16) %rt2};
*   &VON1 @WIRE(mode="straight") {#M1::d %rt1};
*   &VON1 @WIRE(mode="straight") {%rt1 %rt2};
*   &VON1 @WIRE(mode="straight") {%rt2 #M5::d};
*   &VOP1 @WIRE(mode="straight") {%io_port_VOP1::pin %rt3};
*   &VOP1 @WIRE(mode="straight") {#M10::d %rt3};
*   &VOP1 @WIRE(mode="straight") {%rt3 %rt4};
*   &VOP1 @WIRE(mode="straight") {%rt4 #M4::d};
*   &VOP1 @WIRE(mode="straight") {%rt4 (90, 4) #M58::d};
*   &net8 @WIRE(mode="straight") {%io_port_net8::pin (97, -6) (97, 29) %rt5};
*   &net8 @WIRE(mode="straight") {#M5::s %rt5};
*   &net8 @WIRE(mode="straight") {%rt5 #M7::d};
*   &net9 @WIRE(mode="straight") {%io_port_net9::pin (98, -10) (98, 30) %rt6};
*   &net9 @WIRE(mode="straight") {#M4::s %rt6};
*   &net9 @WIRE(mode="straight") {%rt6 #M6::d};
*   &net1 @WIRE(mode="straight") {#M12::d (20, -4) %rt7};
*   &net1 @WIRE(mode="straight") {#M9::d %rt7};
*   &net1 @WIRE(mode="straight") {%rt7 #M1::s};
*   &net3 @WIRE(mode="straight") {#M13::d (0, -5) %rt8};
*   &net3 @WIRE(mode="straight") {#M8::d %rt8};
*   &net3 @WIRE(mode="straight") {%rt8 #M10::s};
*   &net11 @WIRE(mode="straight") {#M13::s %rt9};
*   &net11 @WIRE(mode="straight") {%rt9 #M11::d};
*   &net11 @WIRE(mode="straight") {%rt9 %rt10};
*   &net11 @WIRE(mode="straight") {#M12::s %rt10};
*   &net11 @WIRE(mode="straight") {%rt10 #M64::d};
*   $JUNCTION @ATTACH %rt1 => @PLACE(48, 7.4);
*   $JUNCTION @ATTACH %rt2 => @PLACE(48, 16);
*   $JUNCTION @ATTACH %rt3 => @PLACE(78, 4);
*   $JUNCTION @ATTACH %rt4 => @PLACE(78, 4);
*   $JUNCTION @ATTACH %rt5 => @PLACE(48, 29);
*   $JUNCTION @ATTACH %rt6 => @PLACE(78, 30);
*   $JUNCTION @ATTACH %rt7 => @PLACE(48, -4);
*   $JUNCTION @ATTACH %rt8 => @PLACE(78, -5);
*   $JUNCTION @ATTACH %rt9 => @PLACE(0, 29);
*   $JUNCTION @ATTACH %rt10 => @PLACE(20, 29)
* }
.ends folded_stage

.subckt push_pull VBIAS1 VBIAS2 VBN1 VDD VON VON1 VOP VOP1 VSS net17 net18
M33 net17 VBIAS1 VON1 VON1 pch W=39.05u L=0.18u
M34 VON1 VBIAS2 net17 VSS nch W=10.85u L=0.18u
M36 VOP net17 VSS VSS nch W=191.81u L=0.18u
M40 VOP1 VBIAS2 net18 VSS nch W=10.85u L=0.18u
M41 net18 VBIAS1 VOP1 VOP1 pch W=39.05u L=0.18u
M42 VON net18 VSS VSS nch W=191.81u L=0.18u
M43 VON VOP1 VDD VDD pch W=155.22u L=0.18u
M44 VOP VON1 VDD VDD pch W=155.22u L=0.18u
M55 net17 VBN1 VSS VSS nch W=8.18u L=0.42u
M57 net18 VBN1 VSS VSS nch W=8.18u L=0.42u
* @RNL {
*   &VDD @ADD-TO $SUPPLY_NET_SET;
*   &VSS @ADD-TO $GROUND_NET_SET;
*   {#M34 #M36 #M40 #M42 #M55 #M57} @SET-SYMBOL $NMOS;
*   {#M33 #M41 #M43 #M44} @SET-SYMBOL $PMOS;
*   #M33 @PLACE(0,27) => @ORIENT("R0");
*   #M34 @PLACE(0,5) => @ORIENT("R0");
*   #M55 @PLACE(0,-17) => @ORIENT("R0");
*   #M44 @PLACE(24,27) => @ORIENT("R0");
*   #M36 @PLACE(24,-17) => @ORIENT("R0");
*   #M43 @PLACE(49,27) => @ORIENT("MY");
*   #M42 @PLACE(49,-17) => @ORIENT("MY");
*   #M41 @PLACE(73,27) => @ORIENT("MY");
*   #M40 @PLACE(73,5) => @ORIENT("MY");
*   #M57 @PLACE(73,-17) => @ORIENT("MY");
*   %nets = # @SELECT-NET;
*   %nets @ROUTE-NET;
*   &VBIAS1 @UNROUTE-NET(priority="high");
*   &VBIAS2 @UNROUTE-NET(priority="high");
*   &VBN1 @UNROUTE-NET(priority="high");
*   $PORT_LIST @ATTACH;
* }
* @RNL(type="generated", priority="high", author="rnl-solver 0.1", hash="sig2:c75230fbbf7fe517.a5c19050ce459581", numbering="e76d52aec32e6913") {
*   %ground_stub_M36_s = $GROUND_STUB @ATTACH(gap=3) #M36::s;
*   %ground_stub_M42_s = $GROUND_STUB @ATTACH(gap=3) #M42::s;
*   %ground_stub_M55_s = $GROUND_STUB @ATTACH(gap=3) #M55::s;
*   %ground_stub_M57_s = $GROUND_STUB @ATTACH(gap=3) #M57::s;
*   %supply_stub_M43_s = $SUPPLY_STUB @ATTACH(gap=3) #M43::s;
*   %supply_stub_M44_s = $SUPPLY_STUB @ATTACH(gap=3) #M44::s;
*   %net_label_stub_M33_g = $NET_LABEL_STUB @ATTACH #M33::g;
*   %net_label_stub_M41_g = $NET_LABEL_STUB @ATTACH #M41::g;
*   %net_label_stub_M34_g = $NET_LABEL_STUB @ATTACH #M34::g;
*   %net_label_stub_M40_g = $NET_LABEL_STUB @ATTACH #M40::g;
*   %net_label_stub_M55_g = $NET_LABEL_STUB @ATTACH #M55::g;
*   %net_label_stub_M57_g = $NET_LABEL_STUB @ATTACH #M57::g;
*   %io_port_VBIAS1 = $IO_PORT @ATTACH &VBIAS1;
*   %io_port_VBIAS2 = $IO_PORT @ATTACH &VBIAS2;
*   %io_port_VBN1 = $IO_PORT @ATTACH &VBN1;
*   %io_port_VDD = $IO_PORT @ATTACH &VDD;
*   %io_port_VON = $IO_PORT @ATTACH &VON;
*   %io_port_VON1 = $IO_PORT @ATTACH &VON1;
*   %io_port_VOP = $IO_PORT @ATTACH &VOP;
*   %io_port_VOP1 = $IO_PORT @ATTACH &VOP1;
*   %io_port_VSS = $IO_PORT @ATTACH &VSS;
*   %io_port_net17 = $IO_PORT @ATTACH &net17;
*   %io_port_net18 = $IO_PORT @ATTACH &net18;
*   %rt1 = (49, 1);
*   %rt2 = (-8, 8);
*   %rt3 = (0, 31);
*   %rt4 = (24, -6.4);
*   %rt5 = (54, 27);
*   %rt6 = (73, 31);
*   %rt7 = (0, -13);
*   %rt8 = (3, -13);
*   %rt9 = (55, -17);
*   %rt10 = (55, -10);
*   %rt11 = (73, -10);
*   #M33 @PLACE(0, 27) => @ORIENT("R0");
*   #M34 @PLACE(0, 5) => @ORIENT("R0");
*   #M36 @PLACE(24, -17) => @ORIENT("R0");
*   #M40 @PLACE(73, 5) => @ORIENT("MY");
*   #M41 @PLACE(73, 27) => @ORIENT("MY");
*   #M42 @PLACE(49, -17) => @ORIENT("MY");
*   #M43 @PLACE(49, 27) => @ORIENT("MY");
*   #M44 @PLACE(24, 27) => @ORIENT("R0");
*   #M55 @PLACE(0, -17) => @ORIENT("R0");
*   #M57 @PLACE(73, -17) => @ORIENT("MY");
*   %#1 @PLACE(-9, -23.73);
*   %ground_stub_M36_s @PLACE(0, 0);
*   %ground_stub_M36_s::g @PLACE(24, -21) => @ORIENT("R0");
*   %ground_stub_M42_s @PLACE(0, 0);
*   %ground_stub_M42_s::g @PLACE(49, -21) => @ORIENT("R0");
*   %ground_stub_M55_s @PLACE(0, 0);
*   %ground_stub_M55_s::g @PLACE(0, -21) => @ORIENT("R0");
*   %ground_stub_M57_s @PLACE(0, 0);
*   %ground_stub_M57_s::g @PLACE(73, -21) => @ORIENT("R0");
*   %supply_stub_M43_s @PLACE(0, 0);
*   %supply_stub_M43_s::s @PLACE(49, 31) => @ORIENT("R0");
*   %supply_stub_M44_s @PLACE(0, 0);
*   %supply_stub_M44_s::s @PLACE(24, 31) => @ORIENT("R0");
*   %net_label_stub_M33_g @PLACE(0, 0);
*   %net_label_stub_M33_g::l @PLACE(-3, 27) => @ORIENT("R0");
*   %net_label_stub_M41_g @PLACE(0, 0);
*   %net_label_stub_M41_g::l @PLACE(76, 27) => @ORIENT("MY");
*   %net_label_stub_M34_g @PLACE(0, 0);
*   %net_label_stub_M34_g::l @PLACE(-3, 5) => @ORIENT("R0");
*   %net_label_stub_M40_g @PLACE(0, 0);
*   %net_label_stub_M40_g::l @PLACE(76, 5) => @ORIENT("MY");
*   %net_label_stub_M55_g @PLACE(0, 0);
*   %net_label_stub_M55_g::l @PLACE(-3, -17) => @ORIENT("R0");
*   %net_label_stub_M57_g @PLACE(0, 0);
*   %net_label_stub_M57_g::l @PLACE(76, -17) => @ORIENT("MY");
*   %io_port_VBIAS1 @PLACE(-9, 27) => @ORIENT("R0");
*   %io_port_VBIAS2 @PLACE(-9, 23) => @ORIENT("R0");
*   %io_port_VBN1 @PLACE(-9, 19) => @ORIENT("R0");
*   %io_port_VDD @PLACE(-9, 5) => @ORIENT("R0");
*   %io_port_VON @PLACE(-9, 1) => @ORIENT("R0");
*   %io_port_VON1 @PLACE(-9, -3) => @ORIENT("R0");
*   %io_port_VOP @PLACE(-9, -6.4) => @ORIENT("R0");
*   %io_port_VOP1 @PLACE(-9, -10) => @ORIENT("R0");
*   %io_port_VSS @PLACE(-9, -13.4) => @ORIENT("R0");
*   %io_port_net17 @PLACE(-9, -17) => @ORIENT("R0");
*   %io_port_net18 @PLACE(-9, -21) => @ORIENT("R0");
*   &VON @WIRE(mode="straight") {%io_port_VON::pin %rt1};
*   &VON @WIRE(mode="straight") {#M42::d %rt1};
*   &VON @WIRE(mode="straight") {%rt1 #M43::d};
*   &VON1 @WIRE(mode="straight") {%io_port_VON1::pin (-8, -3) %rt2};
*   &VON1 @WIRE(mode="straight") {%rt2 (-8, 31) %rt3};
*   &VON1 @WIRE(mode="straight") {%rt2 (0, 8) #M34::d};
*   &VON1 @WIRE(mode="straight") {#M33::s %rt3};
*   &VON1 @WIRE(mode="straight") {%rt3 (3, 31) (3, 27) #M44::g};
*   &VOP @WIRE(mode="straight") {%io_port_VOP::pin %rt4};
*   &VOP @WIRE(mode="straight") {#M36::d %rt4};
*   &VOP @WIRE(mode="straight") {%rt4 #M44::d};
*   &VOP1 @WIRE(mode="straight") {%io_port_VOP1::pin (54, -10) %rt5};
*   &VOP1 @WIRE(mode="straight") {#M43::g %rt5};
*   &VOP1 @WIRE(mode="straight") {%rt5 (54, 31) %rt6};
*   &VOP1 @WIRE(mode="straight") {#M40::d (73, 8) (81, 8) (81, 31) %rt6};
*   &VOP1 @WIRE(mode="straight") {#M41::s %rt6};
*   &net17 @WIRE(mode="straight") {%io_port_net17::pin (-8, -17) (-8, -13) %rt7};
*   &net17 @WIRE(mode="straight") {#M55::d %rt7};
*   &net17 @WIRE(mode="straight") {%rt7 #M34::s};
*   &net17 @WIRE(mode="straight") {%rt7 %rt8};
*   &net17 @WIRE(mode="straight") {#M33::d (0, 9) (3, 9) %rt8};
*   &net17 @WIRE(mode="straight") {%rt8 (3, -17) #M36::g};
*   &net18 @WIRE(mode="straight") {%io_port_net18::pin (-8, -21) (-8, -25) (55, -25) %rt9};
*   &net18 @WIRE(mode="straight") {#M42::g %rt9};
*   &net18 @WIRE(mode="straight") {%rt9 %rt10};
*   &net18 @WIRE(mode="straight") {%rt10 (55, 9) (73, 9) #M41::d};
*   &net18 @WIRE(mode="straight") {%rt10 %rt11};
*   &net18 @WIRE(mode="straight") {#M57::d %rt11};
*   &net18 @WIRE(mode="straight") {%rt11 #M40::s};
*   $JUNCTION @ATTACH %rt1 => @PLACE(49, 1);
*   $JUNCTION @ATTACH %rt2 => @PLACE(-8, 8);
*   $JUNCTION @ATTACH %rt3 => @PLACE(0, 31);
*   $JUNCTION @ATTACH %rt4 => @PLACE(24, -6.4);
*   $JUNCTION @ATTACH %rt5 => @PLACE(54, 27);
*   $JUNCTION @ATTACH %rt6 => @PLACE(73, 31);
*   $JUNCTION @ATTACH %rt7 => @PLACE(0, -13);
*   $JUNCTION @ATTACH %rt8 => @PLACE(3, -13);
*   $JUNCTION @ATTACH %rt9 => @PLACE(55, -17);
*   $JUNCTION @ATTACH %rt10 => @PLACE(55, -10);
*   $JUNCTION @ATTACH %rt11 => @PLACE(73, -10)
* }
.ends push_pull

.subckt cm_feedback VBN1 VCMFB VDD VOC VON VOP VSS
M45 VCMFB VOC net23 VSS nch W=16.64u L=0.3u
M46 net21 VOCREF net23 VSS nch W=16.64u L=0.3u
M59 net23 VBN1 VSS VSS nch W=16.03u L=0.6u
M62 net21 net21 VDD VDD pch W=14.26u L=0.6u
M63 VCMFB VCMFB VDD VDD pch W=14.26u L=0.6u
R0 VOP VOC 240K
R1 VOC VON 240K
R2 VDD VOCREF 200K
R3 VOCREF VSS 200K
Rc VOC cv 12K
Cc cv VSS 18p
Cf0 VOP VOC 140f
Cf1 VON VOC 140f
* @RNL {
*   &VDD @ADD-TO $SUPPLY_NET_SET;
*   &VSS @ADD-TO $GROUND_NET_SET;
*   {#M45 #M46 #M59} @SET-SYMBOL $NMOS;
*   {#M62 #M63} @SET-SYMBOL $PMOS;
*   #R2 @PLACE(-24,27) => @ORIENT("R0");
*   #R3 @PLACE(-24,0) => @ORIENT("R0");
*   #M63 @PLACE(0,27) => @ORIENT("R0");
*   #M45 @PLACE(0,8) => @ORIENT("R0");
*   #M62 @PLACE(24,27) => @ORIENT("MY");
*   #M46 @PLACE(24,8) => @ORIENT("MY");
*   #M59 @PLACE(12,-12) => @ORIENT("R0");
*   #R0 @PLACE(48,27) => @ORIENT("R0");
*   #R1 @PLACE(48,0) => @ORIENT("R0");
*   #Cf0 @PLACE(66,27) => @ORIENT("R0");
*   #Cf1 @PLACE(66,0) => @ORIENT("R0");
*   #Rc @PLACE(84,15) => @ORIENT("R0");
*   #Cc @PLACE(84,-8) => @ORIENT("R0");
*   %nets = # @SELECT-NET;
*   %nets @ROUTE-NET;
*   &VBN1 @UNROUTE-NET(priority="high");
*   &VCMFB @UNROUTE-NET(priority="high");
*   $PORT_LIST @ATTACH;
* }
* @RNL(type="generated", priority="high", author="rnl-solver 0.1", hash="sig2:e3ccec038c7003d6.f4a3ef6a6d4e2fc2", numbering="b0db53f3891b04ff") {
*   %ground_stub_M59_s = $GROUND_STUB @ATTACH(gap=3) #M59::s;
*   %ground_stub_R3_n = $GROUND_STUB @ATTACH(gap=3) #R3::n;
*   %ground_stub_Cc_n = $GROUND_STUB @ATTACH(gap=3) #Cc::n;
*   %supply_stub_M62_s = $SUPPLY_STUB @ATTACH(gap=3) #M62::s;
*   %supply_stub_M63_s = $SUPPLY_STUB @ATTACH(gap=3) #M63::s;
*   %supply_stub_R2_p = $SUPPLY_STUB @ATTACH(gap=3) #R2::p;
*   %net_label_stub_M59_g = $NET_LABEL_STUB @ATTACH #M59::g;
*   %net_label_stub_M45_d = $NET_LABEL_STUB @ATTACH #M45::d;
*   %net_label_stub_M63_d = $NET_LABEL_STUB @ATTACH #M63::d;
*   %net_label_stub_M63_g = $NET_LABEL_STUB @ATTACH #M63::g;
*   %io_port_VBN1 = $IO_PORT @ATTACH &VBN1;
*   %io_port_VCMFB = $IO_PORT @ATTACH &VCMFB;
*   %io_port_VDD = $IO_PORT @ATTACH &VDD;
*   %io_port_VOC = $IO_PORT @ATTACH &VOC;
*   %io_port_VON = $IO_PORT @ATTACH &VON;
*   %io_port_VOP = $IO_PORT @ATTACH &VOP;
*   %io_port_VSS = $IO_PORT @ATTACH &VSS;
*   %rt1 = (-4, 4);
*   %rt2 = (48, 4);
*   %rt3 = (48, 8);
*   %rt4 = (66, 8);
*   %rt5 = (66, 18);
*   %rt6 = (48, -8);
*   %rt7 = (52, 31);
*   %rt8 = (12, 5);
*   %rt9 = (24, 18);
*   %rt10 = (-24, 13);
*   #M45 @PLACE(0, 8) => @ORIENT("R0");
*   #M46 @PLACE(24, 8) => @ORIENT("MY");
*   #M59 @PLACE(12, -12) => @ORIENT("R0");
*   #M62 @PLACE(24, 27) => @ORIENT("MY");
*   #M63 @PLACE(0, 27) => @ORIENT("R0");
*   #R0 @PLACE(48, 27) => @ORIENT("R0");
*   #R1 @PLACE(48, 0) => @ORIENT("R0");
*   #R2 @PLACE(-24, 27) => @ORIENT("R0");
*   #R3 @PLACE(-24, 0) => @ORIENT("R0");
*   #Rc @PLACE(84, 15) => @ORIENT("R0");
*   #Cc @PLACE(84, -8) => @ORIENT("R0");
*   #Cf0 @PLACE(66, 27) => @ORIENT("R0");
*   #Cf1 @PLACE(66, 0) => @ORIENT("R0");
*   %#1 @PLACE(-30, -21.73);
*   %ground_stub_M59_s @PLACE(0, 0);
*   %ground_stub_M59_s::g @PLACE(12, -16) => @ORIENT("R0");
*   %ground_stub_R3_n @PLACE(0, 0);
*   %ground_stub_R3_n::g @PLACE(-24, -4) => @ORIENT("R0");
*   %ground_stub_Cc_n @PLACE(0, 0);
*   %ground_stub_Cc_n::g @PLACE(84, -12) => @ORIENT("R0");
*   %supply_stub_M62_s @PLACE(0, 0);
*   %supply_stub_M62_s::s @PLACE(24, 31) => @ORIENT("R0");
*   %supply_stub_M63_s @PLACE(0, 0);
*   %supply_stub_M63_s::s @PLACE(0, 31) => @ORIENT("R0");
*   %supply_stub_R2_p @PLACE(0, 0);
*   %supply_stub_R2_p::s @PLACE(-24, 31) => @ORIENT("R0");
*   %net_label_stub_M59_g @PLACE(0, 0);
*   %net_label_stub_M59_g::l @PLACE(9, -12) => @ORIENT("R0");
*   %net_label_stub_M45_d @PLACE(0, 0);
*   %net_label_stub_M45_d::l @PLACE(0, 10) => @ORIENT("R270");
*   %net_label_stub_M63_d @PLACE(0, 0);
*   %net_label_stub_M63_d::l @PLACE(0, 25) => @ORIENT("R90");
*   %net_label_stub_M63_g @PLACE(0, 0);
*   %net_label_stub_M63_g::l @PLACE(-3, 27) => @ORIENT("R0");
*   %io_port_VBN1 @PLACE(-30, 15) => @ORIENT("R0");
*   %io_port_VCMFB @PLACE(-30, 11.4) => @ORIENT("R0");
*   %io_port_VDD @PLACE(-30, 8) => @ORIENT("R0");
*   %io_port_VOC @PLACE(-30, 4) => @ORIENT("R0");
*   %io_port_VON @PLACE(-30, -8) => @ORIENT("R0");
*   %io_port_VOP @PLACE(-30, -15) => @ORIENT("R0");
*   %io_port_VSS @PLACE(-30, -19) => @ORIENT("R0");
*   &VOC @WIRE(mode="straight") {%io_port_VOC::pin %rt1};
*   &VOC @WIRE(mode="straight") {%rt1 (-4, 8) #M45::g};
*   &VOC @WIRE(mode="straight") {%rt1 %rt2};
*   &VOC @WIRE(mode="straight") {#R1::p %rt2};
*   &VOC @WIRE(mode="straight") {%rt2 %rt3};
*   &VOC @WIRE(mode="straight") {%rt3 #R0::n};
*   &VOC @WIRE(mode="straight") {%rt3 %rt4};
*   &VOC @WIRE(mode="straight") {#Cf1::n (66, -8) (70, -8) (70, 8) %rt4};
*   &VOC @WIRE(mode="straight") {%rt4 %rt5};
*   &VOC @WIRE(mode="straight") {%rt5 #Cf0::n};
*   &VOC @WIRE(mode="straight") {%rt5 (84, 18) #Rc::p};
*   &VON @WIRE(mode="straight") {%io_port_VON::pin %rt6};
*   &VON @WIRE(mode="straight") {%rt6 #R1::n};
*   &VON @WIRE(mode="straight") {%rt6 (53, -8) (53, 4) (66, 4) #Cf1::p};
*   &VOP @WIRE(mode="straight") {%io_port_VOP::pin (52, -15) %rt7};
*   &VOP @WIRE(mode="straight") {#R0::p (48, 31) %rt7};
*   &VOP @WIRE(mode="straight") {%rt7 (66, 31) #Cf0::p};
*   &net23 @WIRE(mode="straight") {#M45::s (0, 5) %rt8};
*   &net23 @WIRE(mode="straight") {#M59::d %rt8};
*   &net23 @WIRE(mode="straight") {%rt8 (24, 5) #M46::s};
*   &net21 @WIRE(mode="straight") {#M46::d %rt9};
*   &net21 @WIRE(mode="straight") {%rt9 #M62::d};
*   &net21 @WIRE(mode="straight") {%rt9 (28, 18) (28, 27) #M62::g};
*   &VOCREF @WIRE(mode="straight") {%rt10 #R3::p};
*   &VOCREF @WIRE(mode="straight") {%rt10 #R2::n};
*   &VOCREF @WIRE(mode="straight") {%rt10 (28, 13) (28, 8) #M46::g};
*   &cv @WIRE(mode="straight") {#Cc::p #Rc::n};
*   $JUNCTION @ATTACH %rt1 => @PLACE(-4, 4);
*   $JUNCTION @ATTACH %rt2 => @PLACE(48, 4);
*   $JUNCTION @ATTACH %rt3 => @PLACE(48, 8);
*   $JUNCTION @ATTACH %rt4 => @PLACE(66, 8);
*   $JUNCTION @ATTACH %rt5 => @PLACE(66, 18);
*   $JUNCTION @ATTACH %rt6 => @PLACE(48, -8);
*   $JUNCTION @ATTACH %rt7 => @PLACE(52, 31);
*   $JUNCTION @ATTACH %rt8 => @PLACE(12, 5);
*   $JUNCTION @ATTACH %rt9 => @PLACE(24, 18);
*   $JUNCTION @ATTACH %rt10 => @PLACE(-24, 13)
* }
.ends cm_feedback

.subckt cascode_bias_n VBN1 VBN2 VBP1 VDD VSS
M17 VBN2 VBP1 VDD VDD pch W=13.94u L=0.42u
M18 net5 VBN1 VSS VSS nch W=7.27u L=0.6u
M19 VBN1 VBN2 net5 VSS nch W=5.15u L=0.6u
M20 net6 VBN2 net10 VSS nch W=4.52u L=0.42u
M21 net10 VBN2 D VSS nch W=4.49u L=0.42u
M25 VBN2 VBN2 net6 VSS nch W=7.93u L=0.42u
M26 D VBN2 net7 VSS nch W=3.42u L=0.42u
M27 net7 VBN2 net12 VSS nch W=2.68u L=0.42u
M28 net12 VBN2 VSS VSS nch W=2.19u L=0.42u
* @RNL {
*   &VDD @ADD-TO $SUPPLY_NET_SET;
*   &VSS @ADD-TO $GROUND_NET_SET;
*   {#M18 #M19 #M20 #M21 #M25 #M26 #M27 #M28} @SET-SYMBOL $NMOS;
*   {#M17} @SET-SYMBOL $PMOS;
*   #M17 @PLACE(0,30) => @ORIENT("R0");
*   #M25 @PLACE(0,14) => @ORIENT("R0");
*   #M20 @PLACE(0,-2) => @ORIENT("R0");
*   #M21 @PLACE(0,-18) => @ORIENT("R0");
*   #M26 @PLACE(0,-34) => @ORIENT("R0");
*   #M27 @PLACE(0,-50) => @ORIENT("R0");
*   #M28 @PLACE(0,-66) => @ORIENT("R0");
*   #M19 @PLACE(24,-50) => @ORIENT("R0");
*   #M18 @PLACE(24,-66) => @ORIENT("R0");
*   %nets = # @SELECT-NET;
*   %nets @ROUTE-NET;
*   &VBN1 @UNROUTE-NET(priority="high");
*   &VBN2 @UNROUTE-NET(priority="high");
*   &VBP1 @UNROUTE-NET(priority="high");
*   $PORT_LIST @ATTACH;
* }
* @RNL(type="generated", priority="high", author="rnl-solver 0.1", hash="sig2:7cb6f3c2132e4693.2a39233dd0541c16", numbering="404c4294584e0ad6") {
*   %ground_stub_M18_s = $GROUND_STUB @ATTACH(gap=3) #M18::s;
*   %ground_stub_M28_s = $GROUND_STUB @ATTACH(gap=3) #M28::s;
*   %supply_stub_M17_s = $SUPPLY_STUB @ATTACH(gap=3) #M17::s;
*   %net_label_stub_M18_g = $NET_LABEL_STUB @ATTACH #M18::g;
*   %net_label_stub_M19_d = $NET_LABEL_STUB @ATTACH #M19::d;
*   %net_label_stub_M17_d = $NET_LABEL_STUB @ATTACH #M17::d;
*   %net_label_stub_M19_g = $NET_LABEL_STUB @ATTACH #M19::g;
*   %net_label_stub_M20_g = $NET_LABEL_STUB @ATTACH #M20::g;
*   %net_label_stub_M21_g = $NET_LABEL_STUB @ATTACH #M21::g;
*   %net_label_stub_M25_d = $NET_LABEL_STUB @ATTACH #M25::d;
*   %net_label_stub_M25_g = $NET_LABEL_STUB @ATTACH #M25::g;
*   %net_label_stub_M26_g = $NET_LABEL_STUB @ATTACH #M26::g;
*   %net_label_stub_M27_g = $NET_LABEL_STUB @ATTACH #M27::g;
*   %net_label_stub_M28_g = $NET_LABEL_STUB @ATTACH #M28::g;
*   %net_label_stub_M17_g = $NET_LABEL_STUB @ATTACH #M17::g;
*   %io_port_VBN1 = $IO_PORT @ATTACH &VBN1;
*   %io_port_VBN2 = $IO_PORT @ATTACH &VBN2;
*   %io_port_VBP1 = $IO_PORT @ATTACH &VBP1;
*   %io_port_VDD = $IO_PORT @ATTACH &VDD;
*   %io_port_VSS = $IO_PORT @ATTACH &VSS;
*   #M17 @PLACE(0, 30) => @ORIENT("R0");
*   #M18 @PLACE(24, -66) => @ORIENT("R0");
*   #M19 @PLACE(24, -50) => @ORIENT("R0");
*   #M20 @PLACE(0, -2) => @ORIENT("R0");
*   #M21 @PLACE(0, -18) => @ORIENT("R0");
*   #M25 @PLACE(0, 14) => @ORIENT("R0");
*   #M26 @PLACE(0, -34) => @ORIENT("R0");
*   #M27 @PLACE(0, -50) => @ORIENT("R0");
*   #M28 @PLACE(0, -66) => @ORIENT("R0");
*   %#1 @PLACE(-8, -66);
*   %ground_stub_M18_s @PLACE(0, 0);
*   %ground_stub_M18_s::g @PLACE(24, -70) => @ORIENT("R0");
*   %ground_stub_M28_s @PLACE(0, 0);
*   %ground_stub_M28_s::g @PLACE(0, -70) => @ORIENT("R0");
*   %supply_stub_M17_s @PLACE(0, 0);
*   %supply_stub_M17_s::s @PLACE(0, 34) => @ORIENT("R0");
*   %net_label_stub_M18_g @PLACE(0, 0);
*   %net_label_stub_M18_g::l @PLACE(21, -66) => @ORIENT("R0");
*   %net_label_stub_M19_d @PLACE(0, 0);
*   %net_label_stub_M19_d::l @PLACE(24, -48) => @ORIENT("R270");
*   %net_label_stub_M17_d @PLACE(0, 0);
*   %net_label_stub_M17_d::l @PLACE(0, 28) => @ORIENT("R90");
*   %net_label_stub_M19_g @PLACE(0, 0);
*   %net_label_stub_M19_g::l @PLACE(21, -50) => @ORIENT("R0");
*   %net_label_stub_M20_g @PLACE(0, 0);
*   %net_label_stub_M20_g::l @PLACE(-3, -2) => @ORIENT("R0");
*   %net_label_stub_M21_g @PLACE(0, 0);
*   %net_label_stub_M21_g::l @PLACE(-3, -18) => @ORIENT("R0");
*   %net_label_stub_M25_d @PLACE(0, 0);
*   %net_label_stub_M25_d::l @PLACE(0, 16) => @ORIENT("R270");
*   %net_label_stub_M25_g @PLACE(0, 0);
*   %net_label_stub_M25_g::l @PLACE(-3, 14) => @ORIENT("R0");
*   %net_label_stub_M26_g @PLACE(0, 0);
*   %net_label_stub_M26_g::l @PLACE(-3, -34) => @ORIENT("R0");
*   %net_label_stub_M27_g @PLACE(0, 0);
*   %net_label_stub_M27_g::l @PLACE(-3, -50) => @ORIENT("R0");
*   %net_label_stub_M28_g @PLACE(0, 0);
*   %net_label_stub_M28_g::l @PLACE(-3, -66) => @ORIENT("R0");
*   %net_label_stub_M17_g @PLACE(0, 0);
*   %net_label_stub_M17_g::l @PLACE(-3, 30) => @ORIENT("R0");
*   %io_port_VBN1 @PLACE(-8, 14) => @ORIENT("R0");
*   %io_port_VBN2 @PLACE(-8, -2) => @ORIENT("R0");
*   %io_port_VBP1 @PLACE(-8, -6) => @ORIENT("R0");
*   %io_port_VDD @PLACE(-8, -10) => @ORIENT("R0");
*   %io_port_VSS @PLACE(-8, -18) => @ORIENT("R0");
*   &net5 @WIRE(mode="straight") {#M18::d #M19::s};
*   &net6 @WIRE(mode="straight") {#M20::d #M25::s};
*   &net10 @WIRE(mode="straight") {#M21::d #M20::s};
*   &D @WIRE(mode="straight") {#M26::d #M21::s};
*   &net7 @WIRE(mode="straight") {#M27::d #M26::s};
*   &net12 @WIRE(mode="straight") {#M28::d #M27::s}
* }
.ends cascode_bias_n

.subckt cascode_bias_p VBN1 VBP1 VBP2 VDD VSS
M14 net2 VBP1 VDD VDD pch W=16.79u L=0.6u
M16 VBP1 VBP2 net2 VDD pch W=6.67u L=0.6u
M22 net13 VBP2 net4 VDD pch W=7.74u L=0.42u
M23 net4 VBP2 net14 VDD pch W=7.87u L=0.42u
M24 net14 VBP2 net15 net15 pch W=7.33u L=0.42u
M29 VBP2 VBN1 VSS VSS nch W=6.76u L=0.42u
M30 net15 VBP2 net16 VDD pch W=6.12u L=0.42u
M31 net16 VBP2 VDD VDD pch W=5.58u L=0.42u
M32 VBP2 VBP2 net13 VDD pch W=5.21u L=0.42u
R8 VBP1 VBN1 9375
* @RNL {
*   &VDD @ADD-TO $SUPPLY_NET_SET;
*   &VSS @ADD-TO $GROUND_NET_SET;
*   {#M29} @SET-SYMBOL $NMOS;
*   {#M14 #M16 #M22 #M23 #M24 #M30 #M31 #M32} @SET-SYMBOL $PMOS;
*   #M14 @PLACE(0,32) => @ORIENT("R0");
*   #M16 @PLACE(0,16) => @ORIENT("R0");
*   #R8 @PLACE(0,-2) => @ORIENT("R0");
*   #M31 @PLACE(24,32) => @ORIENT("R0");
*   #M30 @PLACE(24,16) => @ORIENT("R0");
*   #M24 @PLACE(24,0) => @ORIENT("R0");
*   #M23 @PLACE(24,-16) => @ORIENT("R0");
*   #M22 @PLACE(24,-32) => @ORIENT("R0");
*   #M32 @PLACE(24,-48) => @ORIENT("R0");
*   #M29 @PLACE(24,-64) => @ORIENT("R0");
*   %nets = # @SELECT-NET;
*   %nets @ROUTE-NET;
*   &VBN1 @UNROUTE-NET(priority="high");
*   &VBP1 @UNROUTE-NET(priority="high");
*   &VBP2 @UNROUTE-NET(priority="high");
*   $PORT_LIST @ATTACH;
* }
* @RNL(type="generated", priority="high", author="rnl-solver 0.1", hash="sig2:bd7cc66a48dee48c.6ddfa728cb5f0181", numbering="1507f4337e84a686") {
*   %ground_stub_M29_s = $GROUND_STUB @ATTACH(gap=3) #M29::s;
*   %supply_stub_M14_s = $SUPPLY_STUB @ATTACH(gap=3) #M14::s;
*   %supply_stub_M31_s = $SUPPLY_STUB @ATTACH(gap=3) #M31::s;
*   %net_label_stub_M29_g = $NET_LABEL_STUB @ATTACH #M29::g;
*   %net_label_stub_R8_n = $NET_LABEL_STUB @ATTACH #R8::n;
*   %net_label_stub_M14_g = $NET_LABEL_STUB @ATTACH #M14::g;
*   %net_label_stub_M16_d = $NET_LABEL_STUB @ATTACH #M16::d;
*   %net_label_stub_R8_p = $NET_LABEL_STUB @ATTACH #R8::p;
*   %net_label_stub_M16_g = $NET_LABEL_STUB @ATTACH #M16::g;
*   %net_label_stub_M22_g = $NET_LABEL_STUB @ATTACH #M22::g;
*   %net_label_stub_M23_g = $NET_LABEL_STUB @ATTACH #M23::g;
*   %net_label_stub_M24_g = $NET_LABEL_STUB @ATTACH #M24::g;
*   %net_label_stub_M29_d = $NET_LABEL_STUB @ATTACH #M29::d;
*   %net_label_stub_M30_g = $NET_LABEL_STUB @ATTACH #M30::g;
*   %net_label_stub_M31_g = $NET_LABEL_STUB @ATTACH #M31::g;
*   %net_label_stub_M32_d = $NET_LABEL_STUB @ATTACH #M32::d;
*   %net_label_stub_M32_g = $NET_LABEL_STUB @ATTACH #M32::g;
*   %io_port_VBN1 = $IO_PORT @ATTACH &VBN1;
*   %io_port_VBP1 = $IO_PORT @ATTACH &VBP1;
*   %io_port_VBP2 = $IO_PORT @ATTACH &VBP2;
*   %io_port_VDD = $IO_PORT @ATTACH &VDD;
*   %io_port_VSS = $IO_PORT @ATTACH &VSS;
*   #M14 @PLACE(0, 32) => @ORIENT("R0");
*   #M16 @PLACE(0, 16) => @ORIENT("R0");
*   #M22 @PLACE(24, -32) => @ORIENT("R0");
*   #M23 @PLACE(24, -16) => @ORIENT("R0");
*   #M24 @PLACE(24, 0) => @ORIENT("R0");
*   #M29 @PLACE(24, -64) => @ORIENT("R0");
*   #M30 @PLACE(24, 16) => @ORIENT("R0");
*   #M31 @PLACE(24, 32) => @ORIENT("R0");
*   #M32 @PLACE(24, -48) => @ORIENT("R0");
*   #R8 @PLACE(0, -2) => @ORIENT("R0");
*   %#1 @PLACE(-6, -64);
*   %ground_stub_M29_s @PLACE(0, 0);
*   %ground_stub_M29_s::g @PLACE(24, -68) => @ORIENT("R0");
*   %supply_stub_M14_s @PLACE(0, 0);
*   %supply_stub_M14_s::s @PLACE(0, 36) => @ORIENT("R0");
*   %supply_stub_M31_s @PLACE(0, 0);
*   %supply_stub_M31_s::s @PLACE(24, 36) => @ORIENT("R0");
*   %net_label_stub_M29_g @PLACE(0, 0);
*   %net_label_stub_M29_g::l @PLACE(21, -64) => @ORIENT("R0");
*   %net_label_stub_R8_n @PLACE(0, 0);
*   %net_label_stub_R8_n::l @PLACE(0, -4) => @ORIENT("R90");
*   %net_label_stub_M14_g @PLACE(0, 0);
*   %net_label_stub_M14_g::l @PLACE(-3, 32) => @ORIENT("R0");
*   %net_label_stub_M16_d @PLACE(0, 0);
*   %net_label_stub_M16_d::l @PLACE(0, 14) => @ORIENT("R90");
*   %net_label_stub_R8_p @PLACE(0, 0);
*   %net_label_stub_R8_p::l @PLACE(0, 0) => @ORIENT("R270");
*   %net_label_stub_M16_g @PLACE(0, 0);
*   %net_label_stub_M16_g::l @PLACE(-3, 16) => @ORIENT("R0");
*   %net_label_stub_M22_g @PLACE(0, 0);
*   %net_label_stub_M22_g::l @PLACE(21, -32) => @ORIENT("R0");
*   %net_label_stub_M23_g @PLACE(0, 0);
*   %net_label_stub_M23_g::l @PLACE(21, -16) => @ORIENT("R0");
*   %net_label_stub_M24_g @PLACE(0, 0);
*   %net_label_stub_M24_g::l @PLACE(21, 0) => @ORIENT("R0");
*   %net_label_stub_M29_d @PLACE(0, 0);
*   %net_label_stub_M29_d::l @PLACE(24, -62) => @ORIENT("R270");
*   %net_label_stub_M30_g @PLACE(0, 0);
*   %net_label_stub_M30_g::l @PLACE(21, 16) => @ORIENT("R0");
*   %net_label_stub_M31_g @PLACE(0, 0);
*   %net_label_stub_M31_g::l @PLACE(21, 32) => @ORIENT("R0");
*   %net_label_stub_M32_d @PLACE(0, 0);
*   %net_label_stub_M32_d::l @PLACE(24, -50) => @ORIENT("R90");
*   %net_label_stub_M32_g @PLACE(0, 0);
*   %net_label_stub_M32_g::l @PLACE(21, -48) => @ORIENT("R0");
*   %io_port_VBN1 @PLACE(-6, 14) => @ORIENT("R0");
*   %io_port_VBP1 @PLACE(-6, 0) => @ORIENT("R0");
*   %io_port_VBP2 @PLACE(-6, -4) => @ORIENT("R0");
*   %io_port_VDD @PLACE(-6, -8) => @ORIENT("R0");
*   %io_port_VSS @PLACE(-6, -16) => @ORIENT("R0");
*   &net2 @WIRE(mode="straight") {#M16::s #M14::d};
*   &net13 @WIRE(mode="straight") {#M32::s #M22::d};
*   &net4 @WIRE(mode="straight") {#M22::s #M23::d};
*   &net14 @WIRE(mode="straight") {#M23::s #M24::d};
*   &net15 @WIRE(mode="straight") {#M24::s #M30::d};
*   &net16 @WIRE(mode="straight") {#M30::s #M31::d}
* }
.ends cascode_bias_p

.subckt driver_bias VBIAS1 VBIAS2 VBN1 VBP1 VDD VSS
M0 net22 net22 VDD VDD pch W=5.45u L=0.18u
M2 VBIAS1 VBIAS1 net22 net22 pch W=31.06u L=0.18u
M3 VBIAS2 VBIAS2 net19 VSS nch W=7.30u L=0.18u
M15 net19 net19 VSS VSS nch W=6.96u L=0.18u
M48 VBIAS2 VBP1 VDD VDD pch W=10.59u L=0.42u
M49 VBIAS1 VBN1 VSS VSS nch W=4.84u L=0.42u
* @RNL {
*   &VDD @ADD-TO $SUPPLY_NET_SET;
*   &VSS @ADD-TO $GROUND_NET_SET;
*   {#M3 #M15 #M49} @SET-SYMBOL $NMOS;
*   {#M0 #M2 #M48} @SET-SYMBOL $PMOS;
*   #M0 @PLACE(0,18) => @ORIENT("R0");
*   #M2 @PLACE(0,0) => @ORIENT("R0");
*   #M49 @PLACE(0,-18) => @ORIENT("R0");
*   #M48 @PLACE(28,18) => @ORIENT("R0");
*   #M3 @PLACE(28,0) => @ORIENT("R0");
*   #M15 @PLACE(28,-18) => @ORIENT("R0");
*   %nets = # @SELECT-NET;
*   %nets @ROUTE-NET;
*   &VBIAS1 @UNROUTE-NET(priority="high");
*   &VBIAS2 @UNROUTE-NET(priority="high");
*   &VBN1 @UNROUTE-NET(priority="high");
*   &VBP1 @UNROUTE-NET(priority="high");
*   $PORT_LIST @ATTACH;
* }
* @RNL(type="generated", priority="high", author="rnl-solver 0.1", hash="sig2:ba24d849e7444086.4843650908b318d9", numbering="05007b9e9dc2fe89") {
*   %ground_stub_M15_s = $GROUND_STUB @ATTACH(gap=3) #M15::s;
*   %ground_stub_M49_s = $GROUND_STUB @ATTACH(gap=3) #M49::s;
*   %supply_stub_M0_s = $SUPPLY_STUB @ATTACH(gap=3) #M0::s;
*   %supply_stub_M48_s = $SUPPLY_STUB @ATTACH(gap=3) #M48::s;
*   %net_label_stub_M2_d = $NET_LABEL_STUB @ATTACH #M2::d;
*   %net_label_stub_M2_g = $NET_LABEL_STUB @ATTACH #M2::g;
*   %net_label_stub_M49_d = $NET_LABEL_STUB @ATTACH #M49::d;
*   %net_label_stub_M3_d = $NET_LABEL_STUB @ATTACH #M3::d;
*   %net_label_stub_M3_g = $NET_LABEL_STUB @ATTACH #M3::g;
*   %net_label_stub_M48_d = $NET_LABEL_STUB @ATTACH #M48::d;
*   %net_label_stub_M49_g = $NET_LABEL_STUB @ATTACH #M49::g;
*   %net_label_stub_M48_g = $NET_LABEL_STUB @ATTACH #M48::g;
*   %io_port_VBIAS1 = $IO_PORT @ATTACH &VBIAS1;
*   %io_port_VBIAS2 = $IO_PORT @ATTACH &VBIAS2;
*   %io_port_VBN1 = $IO_PORT @ATTACH &VBN1;
*   %io_port_VBP1 = $IO_PORT @ATTACH &VBP1;
*   %io_port_VDD = $IO_PORT @ATTACH &VDD;
*   %io_port_VSS = $IO_PORT @ATTACH &VSS;
*   %rt1 = (0, 14);
*   %rt2 = (28, -14);
*   #M0 @PLACE(0, 18) => @ORIENT("R0");
*   #M2 @PLACE(0, 0) => @ORIENT("R0");
*   #M3 @PLACE(28, 0) => @ORIENT("R0");
*   #M15 @PLACE(28, -18) => @ORIENT("R0");
*   #M48 @PLACE(28, 18) => @ORIENT("R0");
*   #M49 @PLACE(0, -18) => @ORIENT("R0");
*   %#1 @PLACE(-6, -18.73);
*   %ground_stub_M15_s @PLACE(0, 0);
*   %ground_stub_M15_s::g @PLACE(28, -22) => @ORIENT("R0");
*   %ground_stub_M49_s @PLACE(0, 0);
*   %ground_stub_M49_s::g @PLACE(0, -22) => @ORIENT("R0");
*   %supply_stub_M0_s @PLACE(0, 0);
*   %supply_stub_M0_s::s @PLACE(0, 22) => @ORIENT("R0");
*   %supply_stub_M48_s @PLACE(0, 0);
*   %supply_stub_M48_s::s @PLACE(28, 22) => @ORIENT("R0");
*   %net_label_stub_M2_d @PLACE(0, 0);
*   %net_label_stub_M2_d::l @PLACE(0, -2) => @ORIENT("R90");
*   %net_label_stub_M2_g @PLACE(0, 0);
*   %net_label_stub_M2_g::l @PLACE(-3, 0) => @ORIENT("R0");
*   %net_label_stub_M49_d @PLACE(0, 0);
*   %net_label_stub_M49_d::l @PLACE(0, -16) => @ORIENT("R270");
*   %net_label_stub_M3_d @PLACE(0, 0);
*   %net_label_stub_M3_d::l @PLACE(28, 2) => @ORIENT("R270");
*   %net_label_stub_M3_g @PLACE(0, 0);
*   %net_label_stub_M3_g::l @PLACE(25, 0) => @ORIENT("R0");
*   %net_label_stub_M48_d @PLACE(0, 0);
*   %net_label_stub_M48_d::l @PLACE(28, 16) => @ORIENT("R90");
*   %net_label_stub_M49_g @PLACE(0, 0);
*   %net_label_stub_M49_g::l @PLACE(-3, -18) => @ORIENT("R0");
*   %net_label_stub_M48_g @PLACE(0, 0);
*   %net_label_stub_M48_g::l @PLACE(25, 18) => @ORIENT("R0");
*   %io_port_VBIAS1 @PLACE(-6, 2) => @ORIENT("R0");
*   %io_port_VBIAS2 @PLACE(-6, -2) => @ORIENT("R0");
*   %io_port_VBN1 @PLACE(-6, -5.4) => @ORIENT("R0");
*   %io_port_VBP1 @PLACE(-6, -9) => @ORIENT("R0");
*   %io_port_VDD @PLACE(-6, -12.4) => @ORIENT("R0");
*   %io_port_VSS @PLACE(-6, -16) => @ORIENT("R0");
*   &net22 @WIRE(mode="straight") {#M0::g (-4, 18) (-4, 14) %rt1};
*   &net22 @WIRE(mode="straight") {#M2::s %rt1};
*   &net22 @WIRE(mode="straight") {%rt1 #M0::d};
*   &net19 @WIRE(mode="straight") {#M15::g (24, -18) (24, -14) %rt2};
*   &net19 @WIRE(mode="straight") {#M15::d %rt2};
*   &net19 @WIRE(mode="straight") {%rt2 #M3::s};
*   $JUNCTION @ATTACH %rt1 => @PLACE(0, 14);
*   $JUNCTION @ATTACH %rt2 => @PLACE(28, -14)
* }
.ends driver_bias

.subckt compensation VON VON1 VOP VOP1 net17 net18 net8 net9
C0 VON1 z0 35f
C1 net17 z1 65f
C2 VOP1 z2 35f
C3 net18 z3 65f
C4 net8 z4 234f
C5 net9 z5 234f
Rz0 z0 VOP 12.5K
Rz1 z1 VOP 12.5K
Rz2 z2 VON 12.5K
Rz3 z3 VON 12.5K
Rz4 z4 VOP 0.84K
Rz5 z5 VON 0.84K
* @RNL {
*   #C0 @PLACE(0,16) => @ORIENT("R0");
*   #C1 @PLACE(16,16) => @ORIENT("R0");
*   #C2 @PLACE(32,16) => @ORIENT("R0");
*   #C3 @PLACE(48,16) => @ORIENT("R0");
*   #C4 @PLACE(64,16) => @ORIENT("R0");
*   #C5 @PLACE(80,16) => @ORIENT("R0");
*   #Rz0 @PLACE(0,0) => @ORIENT("R0");
*   #Rz1 @PLACE(16,0) => @ORIENT("R0");
*   #Rz2 @PLACE(32,0) => @ORIENT("R0");
*   #Rz3 @PLACE(48,0) => @ORIENT("R0");
*   #Rz4 @PLACE(64,0) => @ORIENT("R0");
*   #Rz5 @PLACE(80,0) => @ORIENT("R0");
*   %nets = # @SELECT-NET;
*   %nets @ROUTE-NET;
*   $PORT_LIST @ATTACH;
* }
* @RNL(type="generated", priority="high", author="rnl-solver 0.1", hash="sig2:138d419d96d9a368.25667133edf4573c", numbering="be25159a37cc7f03") {
*   %net_label_stub_C0_p = $NET_LABEL_STUB @ATTACH #C0::p;
*   %net_label_stub_C2_p = $NET_LABEL_STUB @ATTACH #C2::p;
*   %net_label_stub_C1_p = $NET_LABEL_STUB @ATTACH #C1::p;
*   %net_label_stub_C3_p = $NET_LABEL_STUB @ATTACH #C3::p;
*   %net_label_stub_C4_p = $NET_LABEL_STUB @ATTACH #C4::p;
*   %net_label_stub_C5_p = $NET_LABEL_STUB @ATTACH #C5::p;
*   %io_port_VON = $IO_PORT @ATTACH &VON;
*   %io_port_VON1 = $IO_PORT @ATTACH &VON1;
*   %io_port_VOP = $IO_PORT @ATTACH &VOP;
*   %io_port_VOP1 = $IO_PORT @ATTACH &VOP1;
*   %io_port_net17 = $IO_PORT @ATTACH &net17;
*   %io_port_net18 = $IO_PORT @ATTACH &net18;
*   %io_port_net8 = $IO_PORT @ATTACH &net8;
*   %io_port_net9 = $IO_PORT @ATTACH &net9;
*   %rt1 = (32, -5);
*   %rt2 = (48, -5);
*   %rt3 = (0, -13);
*   %rt4 = (0, -4);
*   #C0 @PLACE(0, 16) => @ORIENT("R0");
*   #C1 @PLACE(16, 16) => @ORIENT("R0");
*   #C2 @PLACE(32, 16) => @ORIENT("R0");
*   #C3 @PLACE(48, 16) => @ORIENT("R0");
*   #C4 @PLACE(64, 16) => @ORIENT("R0");
*   #C5 @PLACE(80, 16) => @ORIENT("R0");
*   #Rz0 @PLACE(0, 0) => @ORIENT("R0");
*   #Rz1 @PLACE(16, 0) => @ORIENT("R0");
*   #Rz2 @PLACE(32, 0) => @ORIENT("R0");
*   #Rz3 @PLACE(48, 0) => @ORIENT("R0");
*   #Rz4 @PLACE(64, 0) => @ORIENT("R0");
*   #Rz5 @PLACE(80, 0) => @ORIENT("R0");
*   %#1 @PLACE(-6, -35.73);
*   %net_label_stub_C0_p @PLACE(0, 0);
*   %net_label_stub_C0_p::l @PLACE(0, 18) => @ORIENT("R270");
*   %net_label_stub_C2_p @PLACE(0, 0);
*   %net_label_stub_C2_p::l @PLACE(32, 18) => @ORIENT("R270");
*   %net_label_stub_C1_p @PLACE(0, 0);
*   %net_label_stub_C1_p::l @PLACE(16, 18) => @ORIENT("R270");
*   %net_label_stub_C3_p @PLACE(0, 0);
*   %net_label_stub_C3_p::l @PLACE(48, 18) => @ORIENT("R270");
*   %net_label_stub_C4_p @PLACE(0, 0);
*   %net_label_stub_C4_p::l @PLACE(64, 18) => @ORIENT("R270");
*   %net_label_stub_C5_p @PLACE(0, 0);
*   %net_label_stub_C5_p::l @PLACE(80, 18) => @ORIENT("R270");
*   %io_port_VON @PLACE(-6, -5) => @ORIENT("R0");
*   %io_port_VON1 @PLACE(-6, -9) => @ORIENT("R0");
*   %io_port_VOP @PLACE(-6, -13) => @ORIENT("R0");
*   %io_port_VOP1 @PLACE(-6, -17) => @ORIENT("R0");
*   %io_port_net17 @PLACE(-6, -21) => @ORIENT("R0");
*   %io_port_net18 @PLACE(-6, -25) => @ORIENT("R0");
*   %io_port_net8 @PLACE(-6, -29) => @ORIENT("R0");
*   %io_port_net9 @PLACE(-6, -33) => @ORIENT("R0");
*   &VON @WIRE(mode="straight") {%io_port_VON::pin %rt1};
*   &VON @WIRE(mode="straight") {%rt1 #Rz2::n};
*   &VON @WIRE(mode="straight") {%rt1 %rt2};
*   &VON @WIRE(mode="straight") {%rt2 #Rz3::n};
*   &VON @WIRE(mode="straight") {%rt2 (80, -5) #Rz5::n};
*   &VOP @WIRE(mode="straight") {%io_port_VOP::pin %rt3};
*   &VOP @WIRE(mode="straight") {%rt3 %rt4};
*   &VOP @WIRE(mode="straight") {%rt3 (64, -13) #Rz4::n};
*   &VOP @WIRE(mode="straight") {%rt4 #Rz0::n};
*   &VOP @WIRE(mode="straight") {%rt4 (16, -4) #Rz1::n};
*   &z0 @WIRE(mode="straight") {#Rz0::p #C0::n};
*   &z1 @WIRE(mode="straight") {#Rz1::p #C1::n};
*   &z2 @WIRE(mode="straight") {#Rz2::p #C2::n};
*   &z3 @WIRE(mode="straight") {#Rz3::p #C3::n};
*   &z4 @WIRE(mode="straight") {#Rz4::p #C4::n};
*   &z5 @WIRE(mode="straight") {#Rz5::p #C5::n};
*   $JUNCTION @ATTACH %rt1 => @PLACE(32, -5);
*   $JUNCTION @ATTACH %rt2 => @PLACE(48, -5);
*   $JUNCTION @ATTACH %rt3 => @PLACE(0, -13);
*   $JUNCTION @ATTACH %rt4 => @PLACE(0, -4)
* }
.ends compensation

.subckt OTA VDD VIN VIP VON VOP VSS
X_input_shift VBN1 VDD VIN VIP VOC VSS vi_lo_n vi_lo_p input_shift
X_folded_stage VBN1 VBN2 VBP1 VBP2 VCMFB VDD VON1 VOP1 VSS net8 net9 vi_lo_n vi_lo_p folded_stage
X_push_pull VBIAS1 VBIAS2 VBN1 VDD VON VON1 VOP VOP1 VSS net17 net18 push_pull
X_cm_feedback VBN1 VCMFB VDD VOC VON VOP VSS cm_feedback
X_cascode_bias_n VBN1 VBN2 VBP1 VDD VSS cascode_bias_n
X_cascode_bias_p VBN1 VBP1 VBP2 VDD VSS cascode_bias_p
X_driver_bias VBIAS1 VBIAS2 VBN1 VBP1 VDD VSS driver_bias
X_compensation VON VON1 VOP VOP1 net17 net18 net8 net9 compensation
* @RNL {
*   &VDD @REMOVE-FROM $SUPPLY_NET_SET;
*   &VSS @REMOVE-FROM $GROUND_NET_SET;
*   #X_input_shift @PLACE(0,46);
*   #X_folded_stage @PLACE(32,46);
*   #X_push_pull @PLACE(64,46);
*   #X_cm_feedback @PLACE(0,21);
*   #X_compensation @PLACE(32,21);
*   #X_driver_bias @PLACE(64,21);
*   #X_cascode_bias_n @PLACE(0,0);
*   #X_cascode_bias_p @PLACE(32,0);
*   %topnets = # @SELECT-NET;
*   %topnets @UNROUTE-NET(priority="high");
*   $PORT_LIST @ATTACH;
* }
* @RNL(type="generated", priority="high", author="rnl-solver 0.1", hash="sig2:2e39848db33d4e13.a0b77e814e8b5c4f", numbering="76f463e05d9b7f81") {
*   %net_label_stub_X_input_shift_VDD = $NET_LABEL_STUB @ATTACH #X_input_shift:VDD;
*   %net_label_stub_X_folded_stage_VDD = $NET_LABEL_STUB @ATTACH #X_folded_stage:VDD;
*   %net_label_stub_X_push_pull_VDD = $NET_LABEL_STUB @ATTACH #X_push_pull:VDD;
*   %net_label_stub_X_cm_feedback_VDD = $NET_LABEL_STUB @ATTACH #X_cm_feedback:VDD;
*   %net_label_stub_X_cascode_bias_n_VDD = $NET_LABEL_STUB @ATTACH #X_cascode_bias_n:VDD;
*   %net_label_stub_X_cascode_bias_p_VDD = $NET_LABEL_STUB @ATTACH #X_cascode_bias_p:VDD;
*   %net_label_stub_X_driver_bias_VDD = $NET_LABEL_STUB @ATTACH #X_driver_bias:VDD;
*   %net_label_stub_X_input_shift_VIN = $NET_LABEL_STUB @ATTACH #X_input_shift:VIN;
*   %net_label_stub_X_input_shift_VIP = $NET_LABEL_STUB @ATTACH #X_input_shift:VIP;
*   %net_label_stub_X_push_pull_VON = $NET_LABEL_STUB @ATTACH #X_push_pull:VON;
*   %net_label_stub_X_cm_feedback_VON = $NET_LABEL_STUB @ATTACH #X_cm_feedback:VON;
*   %net_label_stub_X_compensation_VON = $NET_LABEL_STUB @ATTACH #X_compensation:VON;
*   %net_label_stub_X_push_pull_VOP = $NET_LABEL_STUB @ATTACH #X_push_pull:VOP;
*   %net_label_stub_X_cm_feedback_VOP = $NET_LABEL_STUB @ATTACH #X_cm_feedback:VOP;
*   %net_label_stub_X_compensation_VOP = $NET_LABEL_STUB @ATTACH #X_compensation:VOP;
*   %net_label_stub_X_input_shift_VSS = $NET_LABEL_STUB @ATTACH #X_input_shift:VSS;
*   %net_label_stub_X_folded_stage_VSS = $NET_LABEL_STUB @ATTACH #X_folded_stage:VSS;
*   %net_label_stub_X_push_pull_VSS = $NET_LABEL_STUB @ATTACH #X_push_pull:VSS;
*   %net_label_stub_X_cm_feedback_VSS = $NET_LABEL_STUB @ATTACH #X_cm_feedback:VSS;
*   %net_label_stub_X_cascode_bias_n_VSS = $NET_LABEL_STUB @ATTACH #X_cascode_bias_n:VSS;
*   %net_label_stub_X_cascode_bias_p_VSS = $NET_LABEL_STUB @ATTACH #X_cascode_bias_p:VSS;
*   %net_label_stub_X_driver_bias_VSS = $NET_LABEL_STUB @ATTACH #X_driver_bias:VSS;
*   %net_label_stub_X_input_shift_VBN1 = $NET_LABEL_STUB @ATTACH #X_input_shift:VBN1;
*   %net_label_stub_X_folded_stage_VBN1 = $NET_LABEL_STUB @ATTACH #X_folded_stage:VBN1;
*   %net_label_stub_X_push_pull_VBN1 = $NET_LABEL_STUB @ATTACH #X_push_pull:VBN1;
*   %net_label_stub_X_cm_feedback_VBN1 = $NET_LABEL_STUB @ATTACH #X_cm_feedback:VBN1;
*   %net_label_stub_X_cascode_bias_n_VBN1 = $NET_LABEL_STUB @ATTACH #X_cascode_bias_n:VBN1;
*   %net_label_stub_X_cascode_bias_p_VBN1 = $NET_LABEL_STUB @ATTACH #X_cascode_bias_p:VBN1;
*   %net_label_stub_X_driver_bias_VBN1 = $NET_LABEL_STUB @ATTACH #X_driver_bias:VBN1;
*   %net_label_stub_X_input_shift_VOC = $NET_LABEL_STUB @ATTACH #X_input_shift:VOC;
*   %net_label_stub_X_cm_feedback_VOC = $NET_LABEL_STUB @ATTACH #X_cm_feedback:VOC;
*   %net_label_stub_X_input_shift_vi_lo_n = $NET_LABEL_STUB @ATTACH #X_input_shift:vi_lo_n;
*   %net_label_stub_X_folded_stage_vi_lo_n = $NET_LABEL_STUB @ATTACH #X_folded_stage:vi_lo_n;
*   %net_label_stub_X_input_shift_vi_lo_p = $NET_LABEL_STUB @ATTACH #X_input_shift:vi_lo_p;
*   %net_label_stub_X_folded_stage_vi_lo_p = $NET_LABEL_STUB @ATTACH #X_folded_stage:vi_lo_p;
*   %net_label_stub_X_folded_stage_VBN2 = $NET_LABEL_STUB @ATTACH #X_folded_stage:VBN2;
*   %net_label_stub_X_cascode_bias_n_VBN2 = $NET_LABEL_STUB @ATTACH #X_cascode_bias_n:VBN2;
*   %net_label_stub_X_folded_stage_VBP1 = $NET_LABEL_STUB @ATTACH #X_folded_stage:VBP1;
*   %net_label_stub_X_cascode_bias_n_VBP1 = $NET_LABEL_STUB @ATTACH #X_cascode_bias_n:VBP1;
*   %net_label_stub_X_cascode_bias_p_VBP1 = $NET_LABEL_STUB @ATTACH #X_cascode_bias_p:VBP1;
*   %net_label_stub_X_driver_bias_VBP1 = $NET_LABEL_STUB @ATTACH #X_driver_bias:VBP1;
*   %net_label_stub_X_folded_stage_VBP2 = $NET_LABEL_STUB @ATTACH #X_folded_stage:VBP2;
*   %net_label_stub_X_cascode_bias_p_VBP2 = $NET_LABEL_STUB @ATTACH #X_cascode_bias_p:VBP2;
*   %net_label_stub_X_folded_stage_VCMFB = $NET_LABEL_STUB @ATTACH #X_folded_stage:VCMFB;
*   %net_label_stub_X_cm_feedback_VCMFB = $NET_LABEL_STUB @ATTACH #X_cm_feedback:VCMFB;
*   %net_label_stub_X_folded_stage_VON1 = $NET_LABEL_STUB @ATTACH #X_folded_stage:VON1;
*   %net_label_stub_X_push_pull_VON1 = $NET_LABEL_STUB @ATTACH #X_push_pull:VON1;
*   %net_label_stub_X_compensation_VON1 = $NET_LABEL_STUB @ATTACH #X_compensation:VON1;
*   %net_label_stub_X_folded_stage_VOP1 = $NET_LABEL_STUB @ATTACH #X_folded_stage:VOP1;
*   %net_label_stub_X_push_pull_VOP1 = $NET_LABEL_STUB @ATTACH #X_push_pull:VOP1;
*   %net_label_stub_X_compensation_VOP1 = $NET_LABEL_STUB @ATTACH #X_compensation:VOP1;
*   %net_label_stub_X_folded_stage_net8 = $NET_LABEL_STUB @ATTACH #X_folded_stage:net8;
*   %net_label_stub_X_compensation_net8 = $NET_LABEL_STUB @ATTACH #X_compensation:net8;
*   %net_label_stub_X_folded_stage_net9 = $NET_LABEL_STUB @ATTACH #X_folded_stage:net9;
*   %net_label_stub_X_compensation_net9 = $NET_LABEL_STUB @ATTACH #X_compensation:net9;
*   %net_label_stub_X_push_pull_VBIAS1 = $NET_LABEL_STUB @ATTACH #X_push_pull:VBIAS1;
*   %net_label_stub_X_driver_bias_VBIAS1 = $NET_LABEL_STUB @ATTACH #X_driver_bias:VBIAS1;
*   %net_label_stub_X_push_pull_VBIAS2 = $NET_LABEL_STUB @ATTACH #X_push_pull:VBIAS2;
*   %net_label_stub_X_driver_bias_VBIAS2 = $NET_LABEL_STUB @ATTACH #X_driver_bias:VBIAS2;
*   %net_label_stub_X_push_pull_net17 = $NET_LABEL_STUB @ATTACH #X_push_pull:net17;
*   %net_label_stub_X_compensation_net17 = $NET_LABEL_STUB @ATTACH #X_compensation:net17;
*   %net_label_stub_X_push_pull_net18 = $NET_LABEL_STUB @ATTACH #X_push_pull:net18;
*   %net_label_stub_X_compensation_net18 = $NET_LABEL_STUB @ATTACH #X_compensation:net18;
*   %io_port_VDD = $IO_PORT @ATTACH &VDD;
*   %io_port_VIN = $IO_PORT @ATTACH &VIN;
*   %io_port_VIP = $IO_PORT @ATTACH &VIP;
*   %io_port_VON = $IO_PORT @ATTACH &VON;
*   %io_port_VOP = $IO_PORT @ATTACH &VOP;
*   %io_port_VSS = $IO_PORT @ATTACH &VSS;
*   #X_input_shift @PLACE(0, 46) => @ORIENT("R0");
*   #X_folded_stage @PLACE(32, 46) => @ORIENT("R0");
*   #X_push_pull @PLACE(64, 46) => @ORIENT("R0");
*   #X_cm_feedback @PLACE(0, 21) => @ORIENT("R0");
*   #X_cascode_bias_n @PLACE(0, 0) => @ORIENT("R0");
*   #X_cascode_bias_p @PLACE(32, 0) => @ORIENT("R0");
*   #X_driver_bias @PLACE(64, 21) => @ORIENT("R0");
*   #X_compensation @PLACE(32, 21) => @ORIENT("R0");
*   %#1 @PLACE(-6, 0);
*   %net_label_stub_X_input_shift_VDD @PLACE(0, 0);
*   %net_label_stub_X_input_shift_VDD::l @PLACE(-4, 47) => @ORIENT("R0");
*   %net_label_stub_X_folded_stage_VDD @PLACE(0, 0);
*   %net_label_stub_X_folded_stage_VDD::l @PLACE(25, 42) => @ORIENT("R0");
*   %net_label_stub_X_push_pull_VDD @PLACE(0, 0);
*   %net_label_stub_X_push_pull_VDD::l @PLACE(58, 45) => @ORIENT("R0");
*   %net_label_stub_X_cm_feedback_VDD @PLACE(0, 0);
*   %net_label_stub_X_cm_feedback_VDD::l @PLACE(-4, 20) => @ORIENT("R0");
*   %net_label_stub_X_cascode_bias_n_VDD @PLACE(0, 0);
*   %net_label_stub_X_cascode_bias_n_VDD::l @PLACE(3, 1) => @ORIENT("MY");
*   %net_label_stub_X_cascode_bias_p_VDD @PLACE(0, 0);
*   %net_label_stub_X_cascode_bias_p_VDD::l @PLACE(35, 1) => @ORIENT("MY");
*   %net_label_stub_X_driver_bias_VDD @PLACE(0, 0);
*   %net_label_stub_X_driver_bias_VDD::l @PLACE(67, 21) => @ORIENT("MY");
*   %net_label_stub_X_input_shift_VIN @PLACE(0, 0);
*   %net_label_stub_X_input_shift_VIN::l @PLACE(-4, 45) => @ORIENT("R0");
*   %net_label_stub_X_input_shift_VIP @PLACE(0, 0);
*   %net_label_stub_X_input_shift_VIP::l @PLACE(-4, 43) => @ORIENT("R0");
*   %net_label_stub_X_push_pull_VON @PLACE(0, 0);
*   %net_label_stub_X_push_pull_VON::l @PLACE(58, 43) => @ORIENT("R0");
*   %net_label_stub_X_cm_feedback_VON @PLACE(0, 0);
*   %net_label_stub_X_cm_feedback_VON::l @PLACE(4, 23) => @ORIENT("MY");
*   %net_label_stub_X_compensation_VON @PLACE(0, 0);
*   %net_label_stub_X_compensation_VON::l @PLACE(28, 24) => @ORIENT("R0");
*   %net_label_stub_X_push_pull_VOP @PLACE(0, 0);
*   %net_label_stub_X_push_pull_VOP::l @PLACE(70, 50) => @ORIENT("MY");
*   %net_label_stub_X_cm_feedback_VOP @PLACE(0, 0);
*   %net_label_stub_X_cm_feedback_VOP::l @PLACE(4, 21) => @ORIENT("MY");
*   %net_label_stub_X_compensation_VOP @PLACE(0, 0);
*   %net_label_stub_X_compensation_VOP::l @PLACE(28, 20) => @ORIENT("R0");
*   %net_label_stub_X_input_shift_VSS @PLACE(0, 0);
*   %net_label_stub_X_input_shift_VSS::l @PLACE(4, 47) => @ORIENT("MY");
*   %net_label_stub_X_folded_stage_VSS @PLACE(0, 0);
*   %net_label_stub_X_folded_stage_VSS::l @PLACE(39, 49) => @ORIENT("MY");
*   %net_label_stub_X_push_pull_VSS @PLACE(0, 0);
*   %net_label_stub_X_push_pull_VSS::l @PLACE(70, 46) => @ORIENT("MY");
*   %net_label_stub_X_cm_feedback_VSS @PLACE(0, 0);
*   %net_label_stub_X_cm_feedback_VSS::l @PLACE(4, 19) => @ORIENT("MY");
*   %net_label_stub_X_cascode_bias_n_VSS @PLACE(0, 0);
*   %net_label_stub_X_cascode_bias_n_VSS::l @PLACE(3, -1) => @ORIENT("MY");
*   %net_label_stub_X_cascode_bias_p_VSS @PLACE(0, 0);
*   %net_label_stub_X_cascode_bias_p_VSS::l @PLACE(35, -1) => @ORIENT("MY");
*   %net_label_stub_X_driver_bias_VSS @PLACE(0, 0);
*   %net_label_stub_X_driver_bias_VSS::l @PLACE(67, 19) => @ORIENT("MY");
*   %net_label_stub_X_input_shift_VBN1 @PLACE(0, 0);
*   %net_label_stub_X_input_shift_VBN1::l @PLACE(-4, 49) => @ORIENT("R0");
*   %net_label_stub_X_folded_stage_VBN1 @PLACE(0, 0);
*   %net_label_stub_X_folded_stage_VBN1::l @PLACE(25, 52) => @ORIENT("R0");
*   %net_label_stub_X_push_pull_VBN1 @PLACE(0, 0);
*   %net_label_stub_X_push_pull_VBN1::l @PLACE(58, 47) => @ORIENT("R0");
*   %net_label_stub_X_cm_feedback_VBN1 @PLACE(0, 0);
*   %net_label_stub_X_cm_feedback_VBN1::l @PLACE(-4, 24) => @ORIENT("R0");
*   %net_label_stub_X_cascode_bias_n_VBN1 @PLACE(0, 0);
*   %net_label_stub_X_cascode_bias_n_VBN1::l @PLACE(-3, 2) => @ORIENT("R0");
*   %net_label_stub_X_cascode_bias_p_VBN1 @PLACE(0, 0);
*   %net_label_stub_X_cascode_bias_p_VBN1::l @PLACE(29, 2) => @ORIENT("R0");
*   %net_label_stub_X_driver_bias_VBN1 @PLACE(0, 0);
*   %net_label_stub_X_driver_bias_VBN1::l @PLACE(61, 19) => @ORIENT("R0");
*   %net_label_stub_X_input_shift_VOC @PLACE(0, 0);
*   %net_label_stub_X_input_shift_VOC::l @PLACE(4, 49) => @ORIENT("MY");
*   %net_label_stub_X_cm_feedback_VOC @PLACE(0, 0);
*   %net_label_stub_X_cm_feedback_VOC::l @PLACE(-4, 18) => @ORIENT("R0");
*   %net_label_stub_X_input_shift_vi_lo_n @PLACE(0, 0);
*   %net_label_stub_X_input_shift_vi_lo_n::l @PLACE(4, 45) => @ORIENT("MY");
*   %net_label_stub_X_folded_stage_vi_lo_n @PLACE(0, 0);
*   %net_label_stub_X_folded_stage_vi_lo_n::l @PLACE(39, 43) => @ORIENT("MY");
*   %net_label_stub_X_input_shift_vi_lo_p @PLACE(0, 0);
*   %net_label_stub_X_input_shift_vi_lo_p::l @PLACE(4, 43) => @ORIENT("MY");
*   %net_label_stub_X_folded_stage_vi_lo_p @PLACE(0, 0);
*   %net_label_stub_X_folded_stage_vi_lo_p::l @PLACE(39, 41) => @ORIENT("MY");
*   %net_label_stub_X_folded_stage_VBN2 @PLACE(0, 0);
*   %net_label_stub_X_folded_stage_VBN2::l @PLACE(25, 50) => @ORIENT("R0");
*   %net_label_stub_X_cascode_bias_n_VBN2 @PLACE(0, 0);
*   %net_label_stub_X_cascode_bias_n_VBN2::l @PLACE(-3, 0) => @ORIENT("R0");
*   %net_label_stub_X_folded_stage_VBP1 @PLACE(0, 0);
*   %net_label_stub_X_folded_stage_VBP1::l @PLACE(25, 48) => @ORIENT("R0");
*   %net_label_stub_X_cascode_bias_n_VBP1 @PLACE(0, 0);
*   %net_label_stub_X_cascode_bias_n_VBP1::l @PLACE(-3, -2) => @ORIENT("R0");
*   %net_label_stub_X_cascode_bias_p_VBP1 @PLACE(0, 0);
*   %net_label_stub_X_cascode_bias_p_VBP1::l @PLACE(29, 0) => @ORIENT("R0");
*   %net_label_stub_X_driver_bias_VBP1 @PLACE(0, 0);
*   %net_label_stub_X_driver_bias_VBP1::l @PLACE(67, 23) => @ORIENT("MY");
*   %net_label_stub_X_folded_stage_VBP2 @PLACE(0, 0);
*   %net_label_stub_X_folded_stage_VBP2::l @PLACE(25, 46) => @ORIENT("R0");
*   %net_label_stub_X_cascode_bias_p_VBP2 @PLACE(0, 0);
*   %net_label_stub_X_cascode_bias_p_VBP2::l @PLACE(29, -2) => @ORIENT("R0");
*   %net_label_stub_X_folded_stage_VCMFB @PLACE(0, 0);
*   %net_label_stub_X_folded_stage_VCMFB::l @PLACE(25, 44) => @ORIENT("R0");
*   %net_label_stub_X_cm_feedback_VCMFB @PLACE(0, 0);
*   %net_label_stub_X_cm_feedback_VCMFB::l @PLACE(-4, 22) => @ORIENT("R0");
*   %net_label_stub_X_folded_stage_VON1 @PLACE(0, 0);
*   %net_label_stub_X_folded_stage_VON1::l @PLACE(25, 40) => @ORIENT("R0");
*   %net_label_stub_X_push_pull_VON1 @PLACE(0, 0);
*   %net_label_stub_X_push_pull_VON1::l @PLACE(58, 41) => @ORIENT("R0");
*   %net_label_stub_X_compensation_VON1 @PLACE(0, 0);
*   %net_label_stub_X_compensation_VON1::l @PLACE(28, 22) => @ORIENT("R0");
*   %net_label_stub_X_folded_stage_VOP1 @PLACE(0, 0);
*   %net_label_stub_X_folded_stage_VOP1::l @PLACE(39, 51) => @ORIENT("MY");
*   %net_label_stub_X_push_pull_VOP1 @PLACE(0, 0);
*   %net_label_stub_X_push_pull_VOP1::l @PLACE(70, 48) => @ORIENT("MY");
*   %net_label_stub_X_compensation_VOP1 @PLACE(0, 0);
*   %net_label_stub_X_compensation_VOP1::l @PLACE(28, 18) => @ORIENT("R0");
*   %net_label_stub_X_folded_stage_net8 @PLACE(0, 0);
*   %net_label_stub_X_folded_stage_net8::l @PLACE(39, 47) => @ORIENT("MY");
*   %net_label_stub_X_compensation_net8 @PLACE(0, 0);
*   %net_label_stub_X_compensation_net8::l @PLACE(36, 20) => @ORIENT("MY");
*   %net_label_stub_X_folded_stage_net9 @PLACE(0, 0);
*   %net_label_stub_X_folded_stage_net9::l @PLACE(39, 45) => @ORIENT("MY");
*   %net_label_stub_X_compensation_net9 @PLACE(0, 0);
*   %net_label_stub_X_compensation_net9::l @PLACE(36, 18) => @ORIENT("MY");
*   %net_label_stub_X_push_pull_VBIAS1 @PLACE(0, 0);
*   %net_label_stub_X_push_pull_VBIAS1::l @PLACE(58, 51) => @ORIENT("R0");
*   %net_label_stub_X_driver_bias_VBIAS1 @PLACE(0, 0);
*   %net_label_stub_X_driver_bias_VBIAS1::l @PLACE(61, 23) => @ORIENT("R0");
*   %net_label_stub_X_push_pull_VBIAS2 @PLACE(0, 0);
*   %net_label_stub_X_push_pull_VBIAS2::l @PLACE(58, 49) => @ORIENT("R0");
*   %net_label_stub_X_driver_bias_VBIAS2 @PLACE(0, 0);
*   %net_label_stub_X_driver_bias_VBIAS2::l @PLACE(61, 21) => @ORIENT("R0");
*   %net_label_stub_X_push_pull_net17 @PLACE(0, 0);
*   %net_label_stub_X_push_pull_net17::l @PLACE(70, 44) => @ORIENT("MY");
*   %net_label_stub_X_compensation_net17 @PLACE(0, 0);
*   %net_label_stub_X_compensation_net17::l @PLACE(36, 24) => @ORIENT("MY");
*   %net_label_stub_X_push_pull_net18 @PLACE(0, 0);
*   %net_label_stub_X_push_pull_net18::l @PLACE(70, 42) => @ORIENT("MY");
*   %net_label_stub_X_compensation_net18 @PLACE(0, 0);
*   %net_label_stub_X_compensation_net18::l @PLACE(36, 22) => @ORIENT("MY");
*   %io_port_VDD @PLACE(-6, -8) => @ORIENT("R0");
*   %io_port_VIN @PLACE(-6, -12) => @ORIENT("R0");
*   %io_port_VIP @PLACE(-6, -16) => @ORIENT("R0");
*   %io_port_VON @PLACE(-6, -20) => @ORIENT("R0");
*   %io_port_VOP @PLACE(-6, -24) => @ORIENT("R0");
*   %io_port_VSS @PLACE(-6, -28) => @ORIENT("R0")
* }
.ends OTA
* @RNL(type="generated", priority="high", author="rnl-solver 0.1", hash="sig2:651f6a80e8f22c7c.1f28584bb8486237") {}
.end
