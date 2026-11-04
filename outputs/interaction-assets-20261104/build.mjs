import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const outputDir='C:/Users/tiany/ue-gj/outputs/interaction-assets-20261104';
const wb=Workbook.create();
const parts=wb.worksheets.add('部件参数');
const standards=wb.worksheets.add('统一制作要求');
const rows=[
['水镜井','石质底座',1,'外径 310，高 15；12–16 边','灰石','固定；小倒角 2–3'],
['水镜井','分层井壁',36,'3 层，每层 12 块；外径 270、内径 200，总高 75','深浅灰石交替','层间错缝；尺寸扰动 ±3%'],
['水镜井','顶部井沿',12,'外径 290、内径 200，高 20；块间缝隙 1–2','偏浅灰石','顶面平整；倒角 2'],
['水镜井','井内暗壁',1,'内径 200，深 120；12–16 边','深灰石','遮住井底穿帮；固定'],
['水镜井','独立水面',1,'直径 196；平面网格，不做厚度','青蓝水面专用材质','无碰撞；沿用现有升水行程 70'],
['水镜井','符文嵌片','6–8','每片宽 18–25、高 12–18、厚 1','灰石底、青绿微光','贴合井沿；激活时渐亮'],
['水镜井','涟漪与光效','1 套','涟漪直径 30–190；光点限定在井口附近','半透明青蓝','特效生成；待机弱、激活增强'],
['拉闸','石质基座',1,'长 90 × 宽 80 × 高 20','深灰石','固定；倒角 3'],
['拉闸','木质立柱',2,'每根 18 × 22 × 95；柱间净距 35–40','棕色木材','固定；轻微尺寸差异'],
['拉闸','支架横梁',1,'长 85 × 宽 22 × 高 18','棕色木材','固定；与立柱接合'],
['拉闸','金属轴座',2,'每个 16 × 12 × 20','暗灰铁','固定；中心孔与转轴对齐'],
['拉闸','转轴',1,'直径 10、长 65；8–12 边圆柱','暗灰铁','原点位于轴心；作为旋转中心'],
['拉闸','手柄杆',1,'长 95；截面约 8 × 10','暗灰铁／深棕木','底端对准转轴；建议摆角 −35° 至 +35°'],
['拉闸','横向握把',1,'长 32、直径 10；8 边圆柱','较亮木色','附着手柄顶端，随手柄运动'],
['拉闸','机械连杆','1–2','长 45–65、宽 6、厚 4','暗灰铁','两端设连接点；随机构联动'],
['拉闸','限位块',2,'每个 12 × 12 × 10','暗灰铁／木材','对应手柄两端位置，避免穿插'],
['拉闸','状态标牌',1,'宽 26 × 高 18 × 厚 3','木底、浅色符号','固定；区分关闭／开启状态']
];
const rules=[
['实体风格','沿用 L1 三阶常值明暗：0.62／0.82／1.0；水面、发光单独处理'],
['分件规则','固定件可合并；水面、手柄、转轴、握把、连杆独立保留'],
['低模精度','圆柱一般 8–12 边，井体 12–16 边；细节优先用轮廓和色块表达'],
['碰撞','井壁、底座使用简化碰撞；水面、符文、特效无碰撞；活动件按交互需要配置'],
['定位基准','水镜井原点放底座中心；拉闸根原点放基座底面中心，手柄原点放转轴中心'],
['交互接入','保留现有交互节点与安全落点，用现有机关进度驱动手柄、水位和激活效果'],
['首版验收','无穿插、无漂浮，手柄转动正确，井口可读，存档恢复后的机关状态一致']
];
function setup(sheet,lastCol,lastRow,title,note,widths){
 sheet.showGridLines=false;sheet.tabColor='#355A48';
 const range=sheet.getRange(`A1:${lastCol}${lastRow}`);
 range.format.font={name:'Arial',size:11,color:'#24332C'};
 range.format.verticalAlignment='center';
 sheet.getRange('A2').values=[[title]];sheet.getRange('A2').format.font={name:'Arial',size:16,bold:true,color:'#234536'};
 sheet.getRange(`A2:${lastCol}2`).format.rowHeight=30;
 sheet.getRange('A3').values=[[note]];sheet.getRange('A3').format.font={name:'Arial',size:10,italic:true,color:'#627267'};sheet.getRange(`A3:${lastCol}3`).format.rowHeight=24;
 sheet.getRange(`A4:${lastCol}4`).format.rowHeight=9;
 sheet.getRange(`A4:${lastCol}4`).format.borders={bottom:{style:'thin',color:'#A8BDAF'}};
 widths.forEach((w,i)=>sheet.getRange(`${String.fromCharCode(65+i)}1:${String.fromCharCode(65+i)}${lastRow}`).format.columnWidthPx=w);
 sheet.getRange(`A5:${lastCol}5`).format={fill:'#355A48',font:{name:'Arial',size:11,bold:true,color:'#FFFFFF'},rowHeight:30,horizontalAlignment:'center',verticalAlignment:'center'};
 sheet.getRange(`A6:${lastCol}${lastRow}`).format.wrapText=true;
 for(let row=6;row<=lastRow;row++){
  sheet.getRange(`A${row}:${lastCol}${row}`).format.rowHeight=48;
  if(row%2===0)sheet.getRange(`A${row}:${lastCol}${row}`).format.fill='#F0F5F1';
 }
}
setup(parts,'F',22,'交互资产部件参数','单位：厘米（cm）；角度另标。首版建议参数，最终按现有交互点与机关行程校准。',[84,134,68,356,174,336]);
parts.getRange('A5:F5').values=[['物件','部件','数量','建议尺寸／生成参数','材质与颜色','活动与制作要求']];
parts.getRange('A6:F22').values=rows;parts.getRange('C6:C22').format.horizontalAlignment='right';parts.getRange('C6:C22').setNumberFormat('0');
parts.getRange('A13:F13').format.borders={top:{style:'medium',color:'#A8BDAF'}};
parts.freezePanes.freezeRows(5);
setup(standards,'B',12,'统一制作要求','适用范围：水镜井、拉闸两套资产；来源：本次对话确认的部件参数表。',[150,850]);
standards.getRange('A5:B5').values=[['项目','统一要求']];standards.getRange('A6:B12').values=rules;
wb.recalculate();
for(const [sheet,range,name] of [[parts,'A1:F22','parts-preview.png'],[standards,'A1:B12','standards-preview.png']]){
 const check=await wb.inspect({kind:'table',range:`'${sheet.name}'!${range}`,include:'values,formulas',tableMaxRows:4,tableMaxCols:6,maxChars:1200});console.log(check.ndjson);
 const preview=await wb.render({sheetName:sheet.name,range,scale:1.4,format:'png'});await fs.writeFile(`${outputDir}/${name}`,new Uint8Array(await preview.arrayBuffer()));
}
const errors=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:30},maxChars:1000});console.log(errors.ndjson);
const file=await SpreadsheetFile.exportXlsx(wb);await file.save(`${outputDir}/水镜井与拉闸_部件参数表.xlsx`);
console.log('EXPORTED '+outputDir+'/水镜井与拉闸_部件参数表.xlsx');