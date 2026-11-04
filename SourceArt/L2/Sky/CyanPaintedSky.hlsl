float3 d=normalize(-Position);float h=saturate(d.z);
float3 sky=lerp(float3(.62,.82,.94),float3(.20,.63,.86),smoothstep(0,.38,h));
sky=lerp(sky,float3(.105,.39,.68),smoothstep(.30,1,h));
float mask=0;float light=0;float farMask=0;
{float3 c=float3(0.8823329,0.0000000,0.4706259);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.0000000,1.0000000,0));float y=dot(d,float3(-0.4706259,-0.0000000,0.8823329));float body=-10;
body=max(body,1-length(float2((x-(-0.1320000))/0.0960000,(y-(0.0000000))/0.0522900)));
body=max(body,1-length(float2((x-(-0.0480000))/0.1140000,(y-(0.0207500))/0.0796800)));
body=max(body,1-length(float2((x-(0.0440000))/0.1060000,(y-(0.0282200))/0.0937900)));
body=max(body,1-length(float2((x-(0.1340000))/0.0900000,(y-(0.0024900))/0.0564400)));
body=max(body,1-length(float2((x-(0.0000000))/0.1720000,(y-(-0.0166000))/0.0439900)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}
{float3 c=float3(0.6530752,0.6530752,0.3833870);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.7071068,0.7071068,0));float y=dot(d,float3(-0.2710955,-0.2710955,0.9235878));float body=-10;
body=max(body,1-length(float2((x-(-0.1742758))/0.1267460,(y-(0.0000000))/0.0352250)));
body=max(body,1-length(float2((x-(-0.0633730))/0.1505109,(y-(0.0139782))/0.0536763)));
body=max(body,1-length(float2((x-(0.0580919))/0.1399487,(y-(0.0190103))/0.0631814)));
body=max(body,1-length(float2((x-(0.1769163))/0.1188244,(y-(0.0016774))/0.0380207)));
body=max(body,1-length(float2((x-(0.0000000))/0.2270866,(y-(-0.0111826))/0.0296338)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}
{float3 c=float3(0.0000000,0.9886817,0.1500285);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-1.0000000,0.0000000,0));float y=dot(d,float3(-0.0000000,-0.1500285,0.9886817));float body=-10;
body=max(body,1-length(float2((x-(-0.1463710))/0.1064516,(y-(0.0000000))/0.0353904)));
body=max(body,1-length(float2((x-(-0.0532258))/0.1264113,(y-(0.0140438))/0.0539283)));
body=max(body,1-length(float2((x-(0.0487903))/0.1175403,(y-(0.0190996))/0.0634781)));
body=max(body,1-length(float2((x-(0.1485887))/0.0997984,(y-(0.0016853))/0.0381992)));
body=max(body,1-length(float2((x-(0.0000000))/0.1907258,(y-(-0.0112351))/0.0297729)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}
{float3 c=float3(-0.5936405,0.5936405,0.5433065);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.7071068,-0.7071068,0));float y=dot(d,float3(0.3841757,-0.3841757,0.8395344));float body=-10;
body=max(body,1-length(float2((x-(-0.0946094))/0.0688068,(y-(0.0000000))/0.0522884)));
body=max(body,1-length(float2((x-(-0.0344034))/0.0817081,(y-(0.0207494))/0.0796776)));
body=max(body,1-length(float2((x-(0.0315365))/0.0759742,(y-(0.0282191))/0.0937871)));
body=max(body,1-length(float2((x-(0.0960429))/0.0645064,(y-(0.0024899))/0.0564383)));
body=max(body,1-length(float2((x-(0.0000000))/0.1232789,(y-(-0.0165995))/0.0439887)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}
{float3 c=float3(-0.9505725,0.0000000,0.3105028);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.0000000,-1.0000000,0));float y=dot(d,float3(0.3105028,-0.0000000,0.9505725));float body=-10;
body=max(body,1-length(float2((x-(-0.1049187))/0.0763045,(y-(0.0000000))/0.0350613)));
body=max(body,1-length(float2((x-(-0.0381522))/0.0906116,(y-(0.0139132))/0.0534267)));
body=max(body,1-length(float2((x-(0.0349729))/0.0842529,(y-(0.0189220))/0.0628877)));
body=max(body,1-length(float2((x-(0.1065083))/0.0715355,(y-(0.0016696))/0.0378439)));
body=max(body,1-length(float2((x-(0.0000000))/0.1367122,(y-(-0.0111306))/0.0294960)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}
{float3 c=float3(-0.6967971,-0.6967971,0.1701399);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(0.7071068,-0.7071068,0));float y=dot(d,float3(0.1203070,0.1203070,0.9854199));float body=-10;
body=max(body,1-length(float2((x-(-0.1601847))/0.1164980,(y-(0.0000000))/0.0355574)));
body=max(body,1-length(float2((x-(-0.0582490))/0.1383414,(y-(0.0141101))/0.0541827)));
body=max(body,1-length(float2((x-(0.0533949))/0.1286332,(y-(0.0191897))/0.0637776)));
body=max(body,1-length(float2((x-(0.1626118))/0.1092169,(y-(0.0016932))/0.0383794)));
body=max(body,1-length(float2((x-(0.0000000))/0.2087256,(y-(-0.0112881))/0.0299134)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}
{float3 c=float3(-0.0000000,-0.8111639,0.5848189);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(1.0000000,-0.0000000,0));float y=dot(d,float3(0.0000000,0.5848189,0.8111639));float body=-10;
body=max(body,1-length(float2((x-(-0.1686623))/0.1226635,(y-(0.0000000))/0.0522836)));
body=max(body,1-length(float2((x-(-0.0613317))/0.1456629,(y-(0.0207475))/0.0796702)));
body=max(body,1-length(float2((x-(0.0562208))/0.1354409,(y-(0.0282165))/0.0937785)));
body=max(body,1-length(float2((x-(0.1712178))/0.1149970,(y-(0.0024897))/0.0564331)));
body=max(body,1-length(float2((x-(0.0000000))/0.2197721,(y-(-0.0165980))/0.0439846)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}
{float3 c=float3(0.6888723,-0.6888723,0.2256322);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(0.7071068,0.7071068,0));float y=dot(d,float3(-0.1595460,0.1595460,0.9742126));float body=-10;
body=max(body,1-length(float2((x-(-0.1162780))/0.0845659,(y-(0.0000000))/0.0348992)));
body=max(body,1-length(float2((x-(-0.0422829))/0.1004219,(y-(0.0138489))/0.0531797)));
body=max(body,1-length(float2((x-(0.0387593))/0.0933748,(y-(0.0188345))/0.0625969)));
body=max(body,1-length(float2((x-(0.1180398))/0.0792805,(y-(0.0016619))/0.0376689)));
body=max(body,1-length(float2((x-(0.0000000))/0.1515138,(y-(-0.0110791))/0.0293596)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
float lit=smoothstep(-.022,.045,y);if(a>mask){light=lit;}mask=max(mask,a);}
{float3 c=float3(0.9763038,0.1968574,0.0898785);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.1976573,0.9802712,0));float y=dot(d,float3(-0.0881054,-0.0177652,0.9959527));float body=-10;
body=max(body,1-length(float2((x-(-0.0759000))/0.0552000,(y-(0.0000000))/0.0113400)));
body=max(body,1-length(float2((x-(-0.0276000))/0.0655500,(y-(0.0045000))/0.0172800)));
body=max(body,1-length(float2((x-(0.0253000))/0.0609500,(y-(0.0061200))/0.0203400)));
body=max(body,1-length(float2((x-(0.0770500))/0.0517500,(y-(0.0005400))/0.0122400)));
body=max(body,1-length(float2((x-(0.0000000))/0.0989000,(y-(-0.0036000))/0.0095400)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(0.7442857,0.6561761,0.1243853);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.6613119,0.7501111,0));float y=dot(d,float3(-0.0933028,-0.0822575,0.9922340));float body=-10;
body=max(body,1-length(float2((x-(-0.0759000))/0.0552000,(y-(0.0000000))/0.0113400)));
body=max(body,1-length(float2((x-(-0.0276000))/0.0655500,(y-(0.0045000))/0.0172800)));
body=max(body,1-length(float2((x-(0.0253000))/0.0609500,(y-(0.0061200))/0.0203400)));
body=max(body,1-length(float2((x-(0.0770500))/0.0517500,(y-(0.0005400))/0.0122400)));
body=max(body,1-length(float2((x-(0.0000000))/0.0989000,(y-(-0.0036000))/0.0095400)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(0.3179121,0.9446567,0.0809673);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.9477684,0.3189593,0));float y=dot(d,float3(-0.0258253,-0.0767383,0.9967168));float body=-10;
body=max(body,1-length(float2((x-(-0.0759000))/0.0552000,(y-(0.0000000))/0.0113400)));
body=max(body,1-length(float2((x-(-0.0276000))/0.0655500,(y-(0.0045000))/0.0172800)));
body=max(body,1-length(float2((x-(0.0253000))/0.0609500,(y-(0.0061200))/0.0203400)));
body=max(body,1-length(float2((x-(0.0770500))/0.0517500,(y-(0.0005400))/0.0122400)));
body=max(body,1-length(float2((x-(0.0000000))/0.0989000,(y-(-0.0036000))/0.0095400)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(-0.1973296,0.9786457,0.0575646);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.9802712,-0.1976573,0));float y=dot(d,float3(0.0113781,-0.0564290,0.9983418));float body=-10;
body=max(body,1-length(float2((x-(-0.0759000))/0.0552000,(y-(0.0000000))/0.0113400)));
body=max(body,1-length(float2((x-(-0.0276000))/0.0655500,(y-(0.0045000))/0.0172800)));
body=max(body,1-length(float2((x-(0.0253000))/0.0609500,(y-(0.0061200))/0.0203400)));
body=max(body,1-length(float2((x-(0.0770500))/0.0517500,(y-(0.0005400))/0.0122400)));
body=max(body,1-length(float2((x-(0.0000000))/0.0989000,(y-(-0.0036000))/0.0095400)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(-0.6575090,0.7457976,0.1070882);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.7501111,-0.6613119,0));float y=dot(d,float3(0.0708187,-0.0803281,0.9942495));float body=-10;
body=max(body,1-length(float2((x-(-0.0759000))/0.0552000,(y-(0.0000000))/0.0113400)));
body=max(body,1-length(float2((x-(-0.0276000))/0.0655500,(y-(0.0045000))/0.0172800)));
body=max(body,1-length(float2((x-(0.0253000))/0.0609500,(y-(0.0061200))/0.0203400)));
body=max(body,1-length(float2((x-(0.0770500))/0.0517500,(y-(0.0005400))/0.0122400)));
body=max(body,1-length(float2((x-(0.0000000))/0.0989000,(y-(-0.0036000))/0.0095400)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(-0.9411836,0.3167433,0.1176738);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(-0.3189593,-0.9477684,0));float y=dot(d,float3(0.1115275,-0.0375331,0.9930523));float body=-10;
body=max(body,1-length(float2((x-(-0.0759000))/0.0552000,(y-(0.0000000))/0.0113400)));
body=max(body,1-length(float2((x-(-0.0276000))/0.0655500,(y-(0.0045000))/0.0172800)));
body=max(body,1-length(float2((x-(0.0253000))/0.0609500,(y-(0.0061200))/0.0203400)));
body=max(body,1-length(float2((x-(0.0770500))/0.0517500,(y-(0.0005400))/0.0122400)));
body=max(body,1-length(float2((x-(0.0000000))/0.0989000,(y-(-0.0036000))/0.0095400)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(-0.9781688,-0.1972334,0.0654576);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(0.1976573,-0.9802712,0));float y=dot(d,float3(0.0641662,0.0129382,0.9978554));float body=-10;
body=max(body,1-length(float2((x-(-0.0759000))/0.0552000,(y-(0.0000000))/0.0113400)));
body=max(body,1-length(float2((x-(-0.0276000))/0.0655500,(y-(0.0045000))/0.0172800)));
body=max(body,1-length(float2((x-(0.0253000))/0.0609500,(y-(0.0061200))/0.0203400)));
body=max(body,1-length(float2((x-(0.0770500))/0.0517500,(y-(0.0005400))/0.0122400)));
body=max(body,1-length(float2((x-(0.0000000))/0.0989000,(y-(-0.0036000))/0.0095400)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(-0.7483588,-0.6597670,0.0683120);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(0.6613119,-0.7501111,0));float y=dot(d,float3(0.0512416,0.0451755,0.9976640));float body=-10;
body=max(body,1-length(float2((x-(-0.0759000))/0.0552000,(y-(0.0000000))/0.0113400)));
body=max(body,1-length(float2((x-(-0.0276000))/0.0655500,(y-(0.0045000))/0.0172800)));
body=max(body,1-length(float2((x-(0.0253000))/0.0609500,(y-(0.0061200))/0.0203400)));
body=max(body,1-length(float2((x-(0.0770500))/0.0517500,(y-(0.0005400))/0.0122400)));
body=max(body,1-length(float2((x-(0.0000000))/0.0989000,(y-(-0.0036000))/0.0095400)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(-0.3166629,-0.9409446,0.1197824);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(0.9477684,-0.3189593,0));float y=dot(d,float3(0.0382057,0.1135259,0.9928002));float body=-10;
body=max(body,1-length(float2((x-(-0.0759000))/0.0552000,(y-(0.0000000))/0.0113400)));
body=max(body,1-length(float2((x-(-0.0276000))/0.0655500,(y-(0.0045000))/0.0172800)));
body=max(body,1-length(float2((x-(0.0253000))/0.0609500,(y-(0.0061200))/0.0203400)));
body=max(body,1-length(float2((x-(0.0770500))/0.0517500,(y-(0.0005400))/0.0122400)));
body=max(body,1-length(float2((x-(0.0000000))/0.0989000,(y-(-0.0036000))/0.0095400)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(0.1965917,-0.9749862,0.1036992);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(0.9802712,0.1976573,0));float y=dot(d,float3(-0.0204969,0.1016533,0.9946087));float body=-10;
body=max(body,1-length(float2((x-(-0.0759000))/0.0552000,(y-(0.0000000))/0.0113400)));
body=max(body,1-length(float2((x-(-0.0276000))/0.0655500,(y-(0.0045000))/0.0172800)));
body=max(body,1-length(float2((x-(0.0253000))/0.0609500,(y-(0.0061200))/0.0203400)));
body=max(body,1-length(float2((x-(0.0770500))/0.0517500,(y-(0.0005400))/0.0122400)));
body=max(body,1-length(float2((x-(0.0000000))/0.0989000,(y-(-0.0036000))/0.0095400)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(0.6602622,-0.7489204,0.0563213);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(0.7501111,0.6613119,0));float y=dot(d,float3(-0.0372459,0.0422472,0.9984127));float body=-10;
body=max(body,1-length(float2((x-(-0.0759000))/0.0552000,(y-(0.0000000))/0.0113400)));
body=max(body,1-length(float2((x-(-0.0276000))/0.0655500,(y-(0.0045000))/0.0172800)));
body=max(body,1-length(float2((x-(0.0253000))/0.0609500,(y-(0.0061200))/0.0203400)));
body=max(body,1-length(float2((x-(0.0770500))/0.0517500,(y-(0.0005400))/0.0122400)));
body=max(body,1-length(float2((x-(0.0000000))/0.0989000,(y-(-0.0036000))/0.0095400)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
farMask=max(farMask,a);}
{float3 c=float3(0.9443639,-0.3178136,0.0846835);float front=smoothstep(.80,.92,dot(d,c));float x=dot(d,float3(0.3189593,0.9477684,0));float y=dot(d,float3(-0.0802603,0.0270106,0.9964079));float body=-10;
body=max(body,1-length(float2((x-(-0.0759000))/0.0552000,(y-(0.0000000))/0.0113400)));
body=max(body,1-length(float2((x-(-0.0276000))/0.0655500,(y-(0.0045000))/0.0172800)));
body=max(body,1-length(float2((x-(0.0253000))/0.0609500,(y-(0.0061200))/0.0203400)));
body=max(body,1-length(float2((x-(0.0770500))/0.0517500,(y-(0.0005400))/0.0122400)));
body=max(body,1-length(float2((x-(0.0000000))/0.0989000,(y-(-0.0036000))/0.0095400)));
float grain=0;float a=smoothstep(-.065,.065,body+grain)*front;
farMask=max(farMask,a);}
sky=lerp(sky,float3(.83,.88,.94),farMask*.65);
float3 cloud=lerp(float3(.48,.64,.80),float3(1.0,.975,.91),light);
cloud=lerp(cloud,float3(1,.99,.96),smoothstep(.72,1,light)*.25);
return lerp(sky,cloud,mask*.96)*Luminance;