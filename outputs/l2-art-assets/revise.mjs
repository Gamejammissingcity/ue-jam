import fs from 'node:fs/promises';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const out='C:/Users/tiany/ue-gj/outputs/l2-art-assets';
const rows=[
['L2-P01','西式药剂铺悬挂招牌','1套','P0','先复用，缺失补做','V优先核对招牌；未逐件确认','木板与铁支架，使用瓶形标记','只定制药铺标识贴图；已有招牌不重建'],
['L2-P02','药剂陈列柜／木架','1组','P0','现成资产优先','F：家具类别已确认；具体柜架待核对','取代中式多抽屉药柜，以家具组合陈列','已有柜架直接使用；仅玩法要求时分离可动部件'],
['L2-P03','药剂瓶与药罐','3款','P0','复用药水类别','F：药水类别已确认；具体款式按版本核对','选择三种现成轮廓，统一暖色与灰绿配色','仅补任务标签、液体颜色；不重复建模'],
['L2-P04','药材包装／任务药包','2款','P0','先复用，缺失补做','F：核对袋、包、容器；未逐件确认','优先用现成容器表达药材；仅指定纸包玩法时保留纸包','只补任务封签；不得因原表要求盲目新建两款'],
['L2-P05','药剂配方书／诊疗记录','1套','P0','复用书籍＋定制内容','F：书籍类别已确认','用现成书籍替代中式纸笺；必须展示单页时才补纸面','制作可读配方页、证据文字与空白底图'],
['L2-P06','取水桶','1套','P0','先复用，缺失补做','F：核对桶类；未逐件确认','沿用包内西式木桶与金属箍造型','交互需要时拆提手、补内壁；水面独立'],
['L2-P07','井绳与挂钩','1套','P0','先复用，缺失补做','F／V：核对井附件；未逐件确认','优先使用已有吊挂组件，按井深调整绳长','仅缺失绳段、挂钩或活动件需补做；运动由程序接入'],
['L2-P08','水镜盆／盛水容器','1套','P0','复用容器＋水面适配','F：核对盆、钵、容器；未逐件确认','选择木盆或石盆，保持干净完整的水面轮廓','先用现成容器；独立水面及水镜效果由技美制作'],
['L2-P09','药剂工具陈设','1组','P1','现成资产优先','F：工具类别已确认；具体物件待核对','取消中式杆秤，选择包内适用工具；无称重玩法则无需秤','直接摆放现成工具，不新增专用秤'],
['L2-P10','研磨钵与杵','1套','P1','先核对；无玩法可省略','F：核对钵、杵；未逐件确认','现成钵杵优先；只做陈设时可用已有器皿替代','仅研磨玩法明确且包内缺失时补做'],
['L2-P11','药材托盘／篮筐','1组','P1','先复用，缺失替代','F：核对托盘、篮筐；未逐件确认','取消竹编匾要求；用现成容器盛放简化药材','容器不重建；确需辨识的任务药材才补模型'],
['L2-P12','干燥草药束','最多3款','P1','先核对；按需补做','F：核对植物道具；V：藤蔓类别已确认','现成植物可用于装饰；藤蔓不默认充当可辨识药材','仅缺失且近景需要时补草药束，不强制三款'],
['L2-P13','饮药杯／碗','2款','P1','先复用，缺失替代','F：核对杯碗；未逐件确认','选择包内器皿，无需制作中式茶碗','仅补独立液面；无饮用交互时保留静态模型'],
['L2-P14','西式灯具／烛台','1款','P1','先复用，缺失替代','F／V：核对灯具、烛台；未逐件确认','取消中式纸灯笼，使用包内适配西式灯具','发光与实际光源由技美、关卡配置；不默认新建'],
['L2-P15','药剂标签与任务封签','1张图集','P1','定制贴图，复用载体','F现成瓶、书等作为载体','统一西式药剂符号、字形与纸张色，保证中文信息可读','提交可编辑文字源文件、无字底图；文字由策划确认']
];
const req=[
['整体风格','西式中世纪药剂铺，建筑和道具跟随两套Quaternius资源的低多边形轮廓。保留L1暖色、大色块与两至三档明暗。'],
['复用原则','先查找并使用现成模型，再改材质、贴图或拆分活动件。缺失且影响玩法或场景辨识的部分才补做。'],
['现有文件','原Excel当前不在输出目录，本版依据本对话15项清单重建，保留原编号并修订制作方式。'],
['核实边界','官网确认的是资产类别，未提供完整逐件文件清单。表内“待核对”不代表已确认存在，不编造模型文件名。'],
['版本范围','官网总模型数含完整产品。免费Standard仅覆盖部分模型，Pro增加模型，Source含引擎工程和源文件。逐件核对持有版本，不默认已购买。'],
['F：道具来源','Fantasy Props MegaKit；家具、书籍、药水、工具等类别由官网确认。https://quaternius.com/packs/fantasypropsmegakit.html'],
['V：建筑来源','Medieval Village MegaKit；墙、地板、楼梯、屋顶、门窗、藤蔓等由官网确认。https://quaternius.com/packs/medievalvillagemegakit.html'],
['建筑复用边界','药铺墙、门窗、楼梯、地板和屋顶直接采用V模块，按网格拼装。建筑主体不计入小物件定制工作量。'],
['本轮实际定制','招牌药铺标识、配方／证据内容、瓶身标签与封签。其余模型先核对资产包，只补缺失且必要的部件。'],
['材质与贴图','沿用共享材质和图集，优先用实例调色。先验证资源UV再替换图集；避免误改共享贴图影响全包。色阶由项目材质控制。'],
['提交文件','复用资产提交包名、版本、原始文件名、导入路径及修改记录。新建／修改模型提交.blend与.fbx，新增贴图提交.png及可编辑源文件，附预览图。'],
['尺寸与分件','厘米单位，UE内核对尺寸和朝向。普通轴心位于底部中心，活动部件位于运动起点。仅交互所需部件拆分，碰撞及交互由项目接入。'],
['样板与验收','先用现成瓶、家具与容器搭一处药剂铺样板，确认L1色阶匹配后批量应用。核对背面、近景可读性、共享材质、轴心及任务物件辨识度。'],
['优先级与数量','P0优先满足玩法与场景身份，P1补充陈设。数量为建议款式量，不是必须新建量；没有对应玩法的陈设允许用现成物件替代。'],
['许可','两官网均标注CC0。保留下载版本与许可文件；Source引擎材质不等于已适配本项目UE版本，导入后验证。']
];
const wb=Workbook.create();
function add(name,title,headers,data,widths,height){
const s=wb.worksheets.add(name);s.showGridLines=false;const end=String.fromCharCode(64+headers.length),n=data.length+4;
s.getRange('A2').values=[[title]];s.getRange('A2').format.font={name:'Arial',size:16,bold:true,color:'#594A32'};
s.getRange('A4:'+end+n).values=[headers,...data];s.getRange('A4:'+end+n).format.font={name:'Arial',size:11,color:'#292D27'};
s.getRange('A4:'+end+n).format.wrapText=true;s.getRange('A4:'+end+n).format.verticalAlignment='center';
s.getRange('A4:'+end+'4').format={fill:'#52634D',font:{name:'Arial',size:11,bold:true,color:'#FFFFFF'},horizontalAlignment:'center',rowHeight:30};
widths.forEach((w,i)=>s.getRange(String.fromCharCode(65+i)+'1:'+String.fromCharCode(65+i)+n).format.columnWidth=w);
for(let r=5;r<=n;r++){s.getRange('A'+r+':'+end+r).format.rowHeight=height;if(r%2)s.getRange('A'+r+':'+end+r).format.fill='#F3F1E9';}
s.freezePanes.freezeRows(4);return s;
}
add('资产清单','L2 美术小物件交付表（西式复用版）',['编号','资产名称','建议款式量','优先级','获取方式','资源与核实状态','风格修改','美术提交范围'],rows,[14,26,14,10,28,46,48,52],76);
add('交付要求','西式风格与资源复用要求',['项目','要求'],req,[25,120],72);
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:'资产清单!A4:H19',tableMaxRows:3,maxChars:1800})).ndjson);
for(const name of ['资产清单','交付要求']){const p=await wb.render({sheetName:name,range:name==='资产清单'?'A1:H19':'A1:B19',scale:1,format:'png'});await fs.writeFile(out+'/'+name+'-西式.png',new Uint8Array(await p.arrayBuffer()));}
await (await SpreadsheetFile.exportXlsx(wb)).save(out+'/L2美术小物件资产交付表_西式复用版.xlsx');
console.log('Exported 15 rows, 2 sheets.');
