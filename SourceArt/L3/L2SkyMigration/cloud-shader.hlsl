float3 d=normalize(-Position);float h=saturate(d.z);
float3 sky=lerp(float3(.68,.82,.91),float3(.25,.64,.85),smoothstep(0,.38,h));
sky=lerp(sky,float3(.12,.43,.72),smoothstep(.30,1,h));
float mask=0;float light=0;float farMask=0;
{float3 c=float3(0.8823329,0.0000000,0.4706259);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.0000000,1.0000000,0));float y=dot(d,float3(-0.4706259,-0.0000000,0.8823329));float body=-10;
body=max(body,1-length(float2((x-(-0.1320000))/0.0825600,(y-(0.0074700))/0.0564732)));
body=max(body,1-length(float2((x-(-0.0345365))/0.1172255,(y-(0.0169788))/0.0787287)));
body=max(body,1-length(float2((x-(0.0585488))/0.1104371,(y-(0.0245578))/0.0747291)));
body=max(body,1-length(float2((x-(0.1362579))/0.0799402,(y-(0.0099589))/0.0384922)));
body=max(body,1-length(float2((x-(-0.0121088))/0.1218860,(y-(-0.0204791))/0.0329604)));
body=max(body,1-length(float2((x-(0.1686572))/0.0307379,(y-(-0.0077023))/0.0272121)));
body=max(body,1-length(float2((x-(-0.1864706))/0.0402058,(y-(-0.0008342))/0.0284732)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}
{float3 c=float3(0.6530752,0.6530752,0.3833870);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.7071068,0.7071068,0));float y=dot(d,float3(-0.2710955,-0.2710955,0.9235878));float body=-10;
body=max(body,1-length(float2((x-(-0.1533275))/0.1271860,(y-(0.0027189))/0.0348045)));
body=max(body,1-length(float2((x-(-0.0543449))/0.1587543,(y-(0.0089504))/0.0427677)));
body=max(body,1-length(float2((x-(0.0468995))/0.1297322,(y-(0.0213680))/0.0430898)));
body=max(body,1-length(float2((x-(0.1557936))/0.0876483,(y-(0.0043247))/0.0284878)));
body=max(body,1-length(float2((x-(-0.0116329))/0.1500514,(y-(-0.0162132))/0.0277589)));
body=max(body,1-length(float2((x-(0.2514821))/0.0465866,(y-(-0.0003636))/0.0209791)));
body=max(body,1-length(float2((x-(-0.2194150))/0.0632953,(y-(-0.0030163))/0.0184428)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}
{float3 c=float3(0.0000000,0.9886817,0.1500285);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-1.0000000,0.0000000,0));float y=dot(d,float3(-0.0000000,-0.1500285,0.9886817));float body=-10;
body=max(body,1-length(float2((x-(-0.1509048))/0.1128296,(y-(-0.0021039))/0.0281981)));
body=max(body,1-length(float2((x-(-0.0701091))/0.1217468,(y-(0.0111376))/0.0367792)));
body=max(body,1-length(float2((x-(0.0350800))/0.0906819,(y-(0.0241379))/0.0475623)));
body=max(body,1-length(float2((x-(0.1506565))/0.0659929,(y-(-0.0004957))/0.0357824)));
body=max(body,1-length(float2((x-(0.0159448))/0.1399444,(y-(-0.0140713))/0.0319176)));
body=max(body,1-length(float2((x-(0.2191945))/0.0470452,(y-(0.0022359))/0.0202665)));
body=max(body,1-length(float2((x-(-0.2013750))/0.0584144,(y-(-0.0078749))/0.0152959)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}
{float3 c=float3(-0.5936405,0.5936405,0.5433065);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.7071068,-0.7071068,0));float y=dot(d,float3(0.3841757,-0.3841757,0.8395344));float body=-10;
body=max(body,1-length(float2((x-(-0.1052265))/0.0684692,(y-(-0.0073950))/0.0356608)));
body=max(body,1-length(float2((x-(-0.0364924))/0.0660930,(y-(0.0235728))/0.0597001)));
body=max(body,1-length(float2((x-(0.0398961))/0.0508784,(y-(0.0327634))/0.0878534)));
body=max(body,1-length(float2((x-(0.1071654))/0.0455059,(y-(-0.0049218))/0.0605037)));
body=max(body,1-length(float2((x-(0.0036594))/0.1088935,(y-(-0.0136602))/0.0453426)));
body=max(body,1-length(float2((x-(0.1247116))/0.0342802,(y-(0.0002940))/0.0247179)));
body=max(body,1-length(float2((x-(-0.1418516))/0.0369450,(y-(-0.0157260))/0.0185323)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}
{float3 c=float3(-0.9505725,0.0000000,0.3105028);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.0000000,-1.0000000,0));float y=dot(d,float3(0.3105028,-0.0000000,0.9505725));float body=-10;
body=max(body,1-length(float2((x-(-0.0986348))/0.0647310,(y-(-0.0032739))/0.0262704)));
body=max(body,1-length(float2((x-(-0.0254534))/0.0621310,(y-(0.0188381))/0.0500465)));
body=max(body,1-length(float2((x-(0.0424115))/0.0575707,(y-(0.0172232))/0.0674177)));
body=max(body,1-length(float2((x-(0.1018477))/0.0603317,(y-(-0.0015402))/0.0390088)));
body=max(body,1-length(float2((x-(-0.0124750))/0.1392733,(y-(-0.0061910))/0.0250981)));
body=max(body,1-length(float2((x-(0.1374304))/0.0383229,(y-(-0.0045604))/0.0135916)));
body=max(body,1-length(float2((x-(-0.1417164))/0.0359497,(y-(-0.0087099))/0.0126832)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}
{float3 c=float3(-0.6967971,-0.6967971,0.1701399);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(0.7071068,-0.7071068,0));float y=dot(d,float3(0.1203070,0.1203070,0.9854199));float body=-10;
body=max(body,1-length(float2((x-(-0.1446810))/0.0825551,(y-(0.0014409))/0.0333078)));
body=max(body,1-length(float2((x-(-0.0597081))/0.0924418,(y-(0.0175873))/0.0580857)));
body=max(body,1-length(float2((x-(0.0363144))/0.1034361,(y-(0.0142379))/0.0657407)));
body=max(body,1-length(float2((x-(0.1456137))/0.1082773,(y-(0.0032158))/0.0326571)));
body=max(body,1-length(float2((x-(-0.0012877))/0.2208048,(y-(-0.0078736))/0.0208728)));
body=max(body,1-length(float2((x-(0.2388943))/0.0526079,(y-(-0.0077922))/0.0140686)));
body=max(body,1-length(float2((x-(-0.2027085))/0.0455796,(y-(-0.0040402))/0.0159096)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}
{float3 c=float3(-0.0000000,-0.8111639,0.5848189);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(1.0000000,-0.0000000,0));float y=dot(d,float3(0.0000000,0.5848189,0.8111639));float body=-10;
body=max(body,1-length(float2((x-(-0.1829705))/0.0810520,(y-(0.0071716))/0.0560498)));
body=max(body,1-length(float2((x-(-0.0813500))/0.1117350,(y-(0.0189284))/0.0821225)));
body=max(body,1-length(float2((x-(0.0488972))/0.1298638,(y-(0.0228816))/0.0797961)));
body=max(body,1-length(float2((x-(0.1833221))/0.1218633,(y-(0.0096954))/0.0393775)));
body=max(body,1-length(float2((x-(0.0204036))/0.2147137,(y-(-0.0185386))/0.0313252)));
body=max(body,1-length(float2((x-(0.2450489))/0.0462395,(y-(-0.0093958))/0.0255866)));
body=max(body,1-length(float2((x-(-0.2422077))/0.0424092,(y-(-0.0010613))/0.0278519)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}
{float3 c=float3(0.6888723,-0.6888723,0.2256322);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(0.7071068,0.7071068,0));float y=dot(d,float3(-0.1595460,0.1595460,0.9742126));float body=-10;
body=max(body,1-length(float2((x-(-0.1249903))/0.0620499,(y-(0.0037587))/0.0359734)));
body=max(body,1-length(float2((x-(-0.0376674))/0.0926200,(y-(0.0091239))/0.0452506)));
body=max(body,1-length(float2((x-(0.0524591))/0.0983782,(y-(0.0198466))/0.0436785)));
body=max(body,1-length(float2((x-(0.1282283))/0.0798259,(y-(0.0053649))/0.0268273)));
body=max(body,1-length(float2((x-(-0.0026900))/0.1250193,(y-(-0.0158301))/0.0258624)));
body=max(body,1-length(float2((x-(0.1489892))/0.0273698,(y-(-0.0016757))/0.0203340)));
body=max(body,1-length(float2((x-(-0.1717836))/0.0306302,(y-(-0.0018932))/0.0188165)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}
{float3 c=float3(0.9763038,0.1968574,0.0898785);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.1976573,0.9802712,0));float y=dot(d,float3(-0.0881054,-0.0177652,0.9959527));float body=-10;
body=max(body,1-length(float2((x-(-0.0759000))/0.0474720,(y-(0.0016200))/0.0122472)));
body=max(body,1-length(float2((x-(-0.0198585))/0.0674047,(y-(0.0036821))/0.0170737)));
body=max(body,1-length(float2((x-(0.0336655))/0.0635013,(y-(0.0053258))/0.0162063)));
body=max(body,1-length(float2((x-(0.0783483))/0.0459656,(y-(0.0021598))/0.0083477)));
body=max(body,1-length(float2((x-(-0.0069626))/0.0700844,(y-(-0.0044412))/0.0071480)));
body=max(body,1-length(float2((x-(0.0969779))/0.0176743,(y-(-0.0016704))/0.0059014)));
body=max(body,1-length(float2((x-(-0.1072206))/0.0231184,(y-(-0.0001809))/0.0061749)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(0.7442857,0.6561761,0.1243853);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.6613119,0.7501111,0));float y=dot(d,float3(-0.0933028,-0.0822575,0.9922340));float body=-10;
body=max(body,1-length(float2((x-(-0.0667767))/0.0553916,(y-(0.0008753))/0.0112046)));
body=max(body,1-length(float2((x-(-0.0236681))/0.0691401,(y-(0.0028814))/0.0137682)));
body=max(body,1-length(float2((x-(0.0204255))/0.0565005,(y-(0.0068790))/0.0138719)));
body=max(body,1-length(float2((x-(0.0678507))/0.0381723,(y-(0.0013922))/0.0091711)));
body=max(body,1-length(float2((x-(-0.0050663))/0.0653499,(y-(-0.0052195))/0.0089364)));
body=max(body,1-length(float2((x-(0.1095246))/0.0202893,(y-(-0.0001170))/0.0067538)));
body=max(body,1-length(float2((x-(-0.0955589))/0.0275662,(y-(-0.0009710))/0.0059373)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(0.3179121,0.9446567,0.0809673);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.9477684,0.3189593,0));float y=dot(d,float3(-0.0258253,-0.0767383,0.9967168));float body=-10;
body=max(body,1-length(float2((x-(-0.0782510))/0.0585073,(y-(-0.0006742))/0.0090354)));
body=max(body,1-length(float2((x-(-0.0363547))/0.0631312,(y-(0.0035688))/0.0117850)));
body=max(body,1-length(float2((x-(0.0181906))/0.0470227,(y-(0.0077344))/0.0152402)));
body=max(body,1-length(float2((x-(0.0781223))/0.0342203,(y-(-0.0001588))/0.0114656)));
body=max(body,1-length(float2((x-(0.0082681))/0.0725675,(y-(-0.0045088))/0.0102272)));
body=max(body,1-length(float2((x-(0.1136623))/0.0243951,(y-(0.0007164))/0.0064939)));
body=max(body,1-length(float2((x-(-0.1044221))/0.0302905,(y-(-0.0025233))/0.0049012)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(-0.1973296,0.9786457,0.0575646);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.9802712,-0.1976573,0));float y=dot(d,float3(0.0113781,-0.0564290,0.9983418));float body=-10;
body=max(body,1-length(float2((x-(-0.0844175))/0.0549291,(y-(-0.0016038))/0.0077339)));
body=max(body,1-length(float2((x-(-0.0292759))/0.0530229,(y-(0.0051123))/0.0129474)));
body=max(body,1-length(float2((x-(0.0320065))/0.0408170,(y-(0.0071055))/0.0190531)));
body=max(body,1-length(float2((x-(0.0859730))/0.0365069,(y-(-0.0010674))/0.0131217)));
body=max(body,1-length(float2((x-(0.0029357))/0.0873593,(y-(-0.0029625))/0.0098336)));
body=max(body,1-length(float2((x-(0.1000494))/0.0275012,(y-(0.0000638))/0.0053607)));
body=max(body,1-length(float2((x-(-0.1137999))/0.0296389,(y-(-0.0034106))/0.0040192)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(-0.6575090,0.7457976,0.1070882);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.7501111,-0.6613119,0));float y=dot(d,float3(0.0708187,-0.0803281,0.9942495));float body=-10;
body=max(body,1-length(float2((x-(-0.0713542))/0.0468275,(y-(-0.0010589))/0.0084967)));
body=max(body,1-length(float2((x-(-0.0184134))/0.0449466,(y-(0.0060929))/0.0161867)));
body=max(body,1-length(float2((x-(0.0306812))/0.0416477,(y-(0.0055706))/0.0218052)));
body=max(body,1-length(float2((x-(0.0736784))/0.0436450,(y-(-0.0004981))/0.0126168)));
body=max(body,1-length(float2((x-(-0.0090246))/0.1007528,(y-(-0.0020024))/0.0081176)));
body=max(body,1-length(float2((x-(0.0994196))/0.0277235,(y-(-0.0014750))/0.0043960)));
body=max(body,1-length(float2((x-(-0.1025201))/0.0260066,(y-(-0.0028171))/0.0041022)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(-0.9411836,0.3167433,0.1176738);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.3189593,-0.9477684,0));float y=dot(d,float3(0.1115275,-0.0375331,0.9930523));float body=-10;
body=max(body,1-length(float2((x-(-0.0685539))/0.0391169,(y-(0.0004595))/0.0106225)));
body=max(body,1-length(float2((x-(-0.0282914))/0.0438015,(y-(0.0056090))/0.0185247)));
body=max(body,1-length(float2((x-(0.0172068))/0.0490109,(y-(0.0045408))/0.0209661)));
body=max(body,1-length(float2((x-(0.0689958))/0.0513048,(y-(0.0010256))/0.0104150)));
body=max(body,1-length(float2((x-(-0.0006102))/0.1046235,(y-(-0.0025110))/0.0066568)));
body=max(body,1-length(float2((x-(0.1131948))/0.0249271,(y-(-0.0024851))/0.0044868)));
body=max(body,1-length(float2((x-(-0.0960490))/0.0215969,(y-(-0.0012885))/0.0050739)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(-0.9781688,-0.1972334,0.0654576);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(0.1976573,-0.9802712,0));float y=dot(d,float3(0.0641662,0.0129382,0.9978554));float body=-10;
body=max(body,1-length(float2((x-(-0.0823388))/0.0364743,(y-(0.0015555))/0.0121569)));
body=max(body,1-length(float2((x-(-0.0366084))/0.0502821,(y-(0.0041055))/0.0178119)));
body=max(body,1-length(float2((x-(0.0220043))/0.0584402,(y-(0.0049629))/0.0173073)));
body=max(body,1-length(float2((x-(0.0824971))/0.0548399,(y-(0.0021029))/0.0085408)));
body=max(body,1-length(float2((x-(0.0091818))/0.0966237,(y-(-0.0040209))/0.0067943)));
body=max(body,1-length(float2((x-(0.1102749))/0.0208083,(y-(-0.0020379))/0.0055496)));
body=max(body,1-length(float2((x-(-0.1089963))/0.0190846,(y-(-0.0002302))/0.0060409)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(-0.7483588,-0.6597670,0.0683120);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(0.6613119,-0.7501111,0));float y=dot(d,float3(0.0512416,0.0451755,0.9976640));float body=-10;
body=max(body,1-length(float2((x-(-0.0815869))/0.0405028,(y-(0.0012213))/0.0116891)));
body=max(body,1-length(float2((x-(-0.0245872))/0.0604573,(y-(0.0029647))/0.0147036)));
body=max(body,1-length(float2((x-(0.0342425))/0.0642159,(y-(0.0064489))/0.0141927)));
body=max(body,1-length(float2((x-(0.0837005))/0.0521060,(y-(0.0017433))/0.0087172)));
body=max(body,1-length(float2((x-(-0.0017559))/0.0816058,(y-(-0.0051438))/0.0084036)));
body=max(body,1-length(float2((x-(0.0972521))/0.0178655,(y-(-0.0005445))/0.0066073)));
body=max(body,1-length(float2((x-(-0.1121310))/0.0199937,(y-(-0.0006152))/0.0061142)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(-0.3166629,-0.9409446,0.1197824);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(0.9477684,-0.3189593,0));float y=dot(d,float3(0.0382057,0.1135259,0.9928002));float body=-10;
body=max(body,1-length(float2((x-(-0.0679957))/0.0487587,(y-(-0.0002357))/0.0096492)));
body=max(body,1-length(float2((x-(-0.0193679))/0.0681551,(y-(0.0032355))/0.0120575)));
body=max(body,1-length(float2((x-(0.0262913))/0.0628346,(y-(0.0076325))/0.0144859)));
body=max(body,1-length(float2((x-(0.0698892))/0.0447614,(y-(0.0002774))/0.0107820)));
body=max(body,1-length(float2((x-(-0.0087294))/0.0686796,(y-(-0.0048473))/0.0100053)));
body=max(body,1-length(float2((x-(0.1035278))/0.0178838,(y-(0.0006220))/0.0066874)));
body=max(body,1-length(float2((x-(-0.0983759))/0.0237728,(y-(-0.0020895))/0.0052263)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(0.1965917,-0.9749862,0.1036992);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(0.9802712,0.1976573,0));float y=dot(d,float3(-0.0204969,0.1016533,0.9946087));float body=-10;
body=max(body,1-length(float2((x-(-0.0722500))/0.0562341,(y-(-0.0014760))/0.0079128)));
body=max(body,1-length(float2((x-(-0.0327341))/0.0687060,(y-(0.0046689))/0.0123066)));
body=max(body,1-length(float2((x-(0.0161021))/0.0551340,(y-(0.0074255))/0.0179172)));
body=max(body,1-length(float2((x-(0.0722448))/0.0372613,(y-(-0.0009470))/0.0128370)));
body=max(body,1-length(float2((x-(0.0040054))/0.0656859,(y-(-0.0034041))/0.0101266)));
body=max(body,1-length(float2((x-(0.1149335))/0.0208520,(y-(0.0003892))/0.0057163)));
body=max(body,1-length(float2((x-(-0.0987857))/0.0281294,(y-(-0.0032976))/0.0041936)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(0.6602622,-0.7489204,0.0563213);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(0.7501111,0.6613119,0));float y=dot(d,float3(-0.0372459,0.0422472,0.9984127));float body=-10;
body=max(body,1-length(float2((x-(-0.0847449))/0.0583945,(y-(-0.0013593))/0.0080762)));
body=max(body,1-length(float2((x-(-0.0345091))/0.0617759,(y-(0.0059470))/0.0152217)));
body=max(body,1-length(float2((x-(0.0266789))/0.0457854,(y-(0.0060183))/0.0213320)));
body=max(body,1-length(float2((x-(0.0854491))/0.0341551,(y-(-0.0008043))/0.0129926)));
body=max(body,1-length(float2((x-(0.0076972))/0.0744406,(y-(-0.0021410))/0.0086561)));
body=max(body,1-length(float2((x-(0.1057186))/0.0249697,(y-(-0.0010289))/0.0045868)));
body=max(body,1-length(float2((x-(-0.1124352))/0.0304210,(y-(-0.0031289))/0.0039656)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(0.9443639,-0.3178136,0.0846835);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(0.3189593,0.9477684,0));float y=dot(d,float3(-0.0802603,0.0270106,0.9964079));float body=-10;
body=max(body,1-length(float2((x-(-0.0772708))/0.0539295,(y-(0.0000072))/0.0099892)));
body=max(body,1-length(float2((x-(-0.0206855))/0.0515685,(y-(0.0058948))/0.0181228)));
body=max(body,1-length(float2((x-(0.0341426))/0.0404594,(y-(0.0047045))/0.0215907)));
body=max(body,1-length(float2((x-(0.0796909))/0.0373270,(y-(0.0005744))/0.0111059)));
body=max(body,1-length(float2((x-(-0.0059889))/0.0896333,(y-(-0.0022193))/0.0069457)));
body=max(body,1-length(float2((x-(0.0966875))/0.0277392,(y-(-0.0023285))/0.0043373)));
body=max(body,1-length(float2((x-(-0.1085081))/0.0292574,(y-(-0.0017384))/0.0047518)));
float grain=.009*sin(x*90+sin(y*110)*1.3);float a=smoothstep(-.055,.075,body+grain)*front;
farMask=max(farMask,a);}
sky=lerp(sky,float3(.83,.88,.94),farMask*.65);
float3 cloud=lerp(float3(.48,.64,.80),float3(1.0,.975,.91),light);
cloud=lerp(cloud,float3(1,.99,.96),smoothstep(.72,1,light)*.25);
return lerp(sky,cloud,mask*.96)*Luminance;