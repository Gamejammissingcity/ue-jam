import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const out='C:/Users/tiany/ue-gj/outputs/l2-art-assets';
const rows=[
['L2-P01','中式药铺招牌','1套','P0','木质牌匾，暖棕底色；文字清楚，字样待策划确认','牌匾模型与文字贴图分开，便于改字'],
['L2-P02','小型抽屉药柜','1套','P0','中式药柜特征明确；抽屉标签采用大字、简化排布','柜体与至少一个可动抽屉分件；其余抽屉可合并'],
['L2-P03','药罐／陶瓷药瓶','3款','P0','高、中、矮三种轮廓；米白、土黄、灰绿配色','共用材质；罐身与可开盖的盖子分件'],
['L2-P04','包药纸包','2款','P0','折叠纸包与捆绳纸包，轮廓简洁','标签或印记可替换；若作为证据，预留清晰展示面'],
['L2-P05','药方／诊疗纸笺','1套','P0','泛黄纸张、少量折痕；避免密集假文字','提交空白底图与文字覆盖图；正式内容待策划提供'],
['L2-P06','取水木桶','1套','P0','木板拼接、深色箍圈，风格与L1木构一致','桶体、提手分件；桶内水面独立'],
['L2-P07','井绳与挂钩','1套','P0','粗绳轮廓清楚，挂钩造型简化','绳索单独提交，便于按井深调整；是否配合动画待程序确认'],
['L2-P08','水盆／水镜容器','1套','P0','中式木盆或陶盆，盆沿清楚，内部留出完整水面','盆体与水面分离；水面效果由技美接入'],
['L2-P09','中式药秤','1套','P1','小杆秤、秤盘和秤砣，简化细绳和金属细节','杆、盘、砣分件，静态摆设可另交合并版'],
['L2-P10','捣药钵与药杵','1套','P1','石质或陶质，厚实轮廓，大块明暗','钵与杵分件'],
['L2-P11','晒药竹匾','1套＋2种药材填充','P1','竹编采用简化贴图；药材以成簇色块表达','竹匾与药材分离，避免逐根制作高面数药材'],
['L2-P12','悬挂草药束','3款','P1','叶片、根茎、花穗三种轮廓；低饱和绿色与土黄色','绳结与药材可合并；共用材质'],
['L2-P13','饮药碗／小茶碗','2款','P1','碗口略不规则，哑光陶瓷','液面独立，空碗与盛液版本共用模型'],
['L2-P14','中式灯笼／桌灯','1款','P1','木框、纸罩，暖黄色；避免复杂镂空','发光区域独立材质槽，实际光源由关卡配置'],
['L2-P15','药柜标签与小木签','1张图集','P1','字体和颜色统一，适合近距离阅读','提交可编辑文字源文件；药名待策划确认']
];
const req=[
['风格参考','L1暖色手绘色块；两至三档明暗，弱化高光与细碎纹理。近距离物件补充手绘细节。'],
['范围与数量','数量为建议值，最终按场景摆放确认。普通桌椅、木箱、货架、石块优先复用资源包。'],
['优先级','P0：优先完成的特色物件与交互相关物件；P1：补充场景陈设。'],
['提交文件','源文件.blend、导出模型.fbx、贴图.png，附资产预览图。'],
['命名','模型SM_L2_名称；贴图T_L2_名称_BaseColor。采用英文或拼音并保持一致。'],
['尺度与轴心','按真实厘米尺寸制作。普通物件轴心置于底部中心，可动零件轴心置于旋转或移动起点。导出后核对UE尺寸与朝向。'],
['材质','以基础色贴图为主，尽量共用材质与图集；不要把固定灯光阴影画死在贴图里。色阶由项目材质统一控制。'],
['分件','可拾取、开盖、拉抽屉、提水的物件按动作分件。美术提交模型，交互与碰撞由项目接入。'],
['文字','招牌、药方、证据标签的正式文字先确认再定稿，底图保留无字版本。'],
['验收','在UE中检查近景轮廓、比例、材质、背面和分件轴心，并与L1原木参考放在同一灯光下对比。'],
['制作顺序','先完成P0样板中的药罐、纸包、木桶各一个，确认风格后批量制作。井与水镜相关物件如已有正式模型，优先改材质并复用。']
];
const wb=Workbook.create();
function setup(name,title,headers,data,widths){
 const s=wb.worksheets.add(name);s.showGridLines=false;
 const end=String.fromCharCode(64+headers.length),n=data.length+4;
 s.getRange('A2').values=[[title]];
 s.getRange('A2').format.font={name:'Arial',size:16,bold:true,color:'#594A32'};
 s.getRange('A4:'+end+n).values=[headers,...data];
 s.getRange('A4:'+end+n).format.font={name:'Arial',size:11,color:'#292D27'};
 s.getRange('A4:'+end+n).format.wrapText=true;
 s.getRange('A4:'+end+n).format.verticalAlignment='center';
 s.getRange('A4:'+end+'4').format={fill:'#52634D',font:{name:'Arial',size:11,bold:true,color:'#FFFFFF'},horizontalAlignment:'center',rowHeight:30};
 widths.forEach((w,i)=>s.getRange(String.fromCharCode(65+i)+'1:'+String.fromCharCode(65+i)+n).format.columnWidth=w);
 for(let r=5;r<=n;r++){s.getRange('A'+r+':'+end+r).format.rowHeight=name==='资产清单'?68:62;if(r%2===1)s.getRange('A'+r+':'+end+r).format.fill='#F3F1E9';}
 s.freezePanes.freezeRows(4);return s;
}
const s=setup('资产清单','L2 美术小物件资产交付表',['编号','资产名称','建议制作量','优先级','制作要求','提交说明'],rows,[14,25,22,10,52,55]);
s.getRange('D5:D12').format.fill='#F5DEAD';
setup('交付要求','L2 小物件交付要求',['项目','要求'],req,[22,110]);
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:'资产清单!A4:F19',tableMaxRows:16,tableMaxCols:6,maxChars:1600})).ndjson);
for(const [name,range] of [['资产清单','A1:F19'],['交付要求','A1:B15']]){
 const p=await wb.render({sheetName:name,range,scale:1,format:'png'});
 await fs.writeFile(out+'/'+name+'.png',new Uint8Array(await p.arrayBuffer()));
}
const f=await SpreadsheetFile.exportXlsx(wb);await f.save(out+'/L2美术小物件资产交付表.xlsx');
console.log('EXPORTED '+rows.length+' assets');
