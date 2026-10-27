#include "JamBlueprintAuthoring.h"
#include "Modules/ModuleManager.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Engine/Blueprint.h"
#include "Engine/SimpleConstructionScript.h"
#include "Engine/SCS_Node.h"
#include "EdGraphSchema_K2.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Kismet2/CompilerResultsLog.h"
#include "K2Node_CallFunction.h"
#include "K2Node_CallArrayFunction.h"
#include "K2Node_CallDelegate.h"
#include "K2Node_AddDelegate.h"
#include "K2Node_CreateDelegate.h"
#include "K2Node_Message.h"
#include "K2Node_Event.h"
#include "K2Node_CustomEvent.h"
#include "K2Node_FunctionEntry.h"
#include "K2Node_FunctionResult.h"
#include "K2Node_VariableGet.h"
#include "K2Node_VariableSet.h"
#include "K2Node_IfThenElse.h"
#include "K2Node_DynamicCast.h"
#include "K2Node_Self.h"
#include "K2Node_InputKey.h"
#include "K2Node_ExecutionSequence.h"
#include "K2Node_BreakStruct.h"
#include "UObject/SavePackage.h"
#include "Misc/PackageName.h"
#include "EditorAssetLibrary.h"

IMPLEMENT_MODULE(FDefaultModuleImpl, JamAuthoring)

namespace JamGraph
{
using J = TSharedPtr<FJsonObject>;
static FString S(J O, const TCHAR* K, FString Default = TEXT("")) { FString V; return O->TryGetStringField(K,V) ? V : Default; }
static UClass* Class(const FString& P) { return P.IsEmpty() ? nullptr : LoadObject<UClass>(nullptr,*P); }
static FEdGraphPinType Type(J O)
{
    FEdGraphPinType T; T.PinCategory=FName(*S(O,TEXT("type"),TEXT("bool")));
    FString C=S(O,TEXT("class")); if(!C.IsEmpty()) T.PinSubCategoryObject=Class(C);
    FString Struct=S(O,TEXT("struct")); if(!Struct.IsEmpty()) T.PinSubCategoryObject=LoadObject<UScriptStruct>(nullptr,*Struct);
    if(T.PinCategory==TEXT("real")) T.PinSubCategory=TEXT("double");
    if(O->HasField(TEXT("array")) && O->GetBoolField(TEXT("array"))) T.ContainerType=EPinContainerType::Array;
    return T;
}
template<class T> T* Node(UEdGraph* G) { T* N=NewObject<T>(G); G->AddNode(N,true,false); N->CreateNewGuid(); return N; }
static UEdGraphPin* Pin(UEdGraphNode* N,const FString& Name,EEdGraphPinDirection D)
{
    for(auto* P:N->Pins) if(P->PinName.ToString()==Name && P->Direction==D) return P;
    return nullptr;
}
}

FString UJamBlueprintAuthoring::ApplySpec(const FString& Json)
{
    using namespace JamGraph;
    J Spec; if(!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json),Spec)) return TEXT("ERROR invalid JSON");
    FString Path=S(Spec,TEXT("path"));
    // Authoring only creates new assets. Existing teammate assets are never overwritten.
    if(UEditorAssetLibrary::DoesAssetExist(Path)) return TEXT("ERROR asset already exists: ")+Path;
    UClass* Parent=Class(S(Spec,TEXT("parent"),TEXT("/Script/Engine.Actor")));
    if(!Parent) return TEXT("ERROR parent class missing");
    bool Interface=S(Spec,TEXT("kind"))==TEXT("interface");
    UBlueprint* BP=FKismetEditorUtilities::CreateBlueprint(Parent,CreatePackage(*Path),FName(*FPackageName::GetLongPackageAssetName(Path)),Interface?BPTYPE_Interface:BPTYPE_Normal,UBlueprint::StaticClass(),UBlueprintGeneratedClass::StaticClass());
    if(!BP) return TEXT("ERROR create blueprint");
    const TArray<TSharedPtr<FJsonValue>>* Items;
    if(Spec->TryGetArrayField(TEXT("variables"),Items)) for(auto V:*Items)
    {
        J O=V->AsObject(); FName Name(*S(O,TEXT("name")));
        if(!FBlueprintEditorUtils::AddMemberVariable(BP,Name,Type(O),S(O,TEXT("default")))) return TEXT("ERROR variable ")+Name.ToString();
        FBlueprintEditorUtils::SetBlueprintOnlyEditableFlag(BP,Name,false);
        FBlueprintEditorUtils::SetBlueprintVariableCategory(BP,Name,nullptr,FText::FromString(TEXT("Jam")));
        if(O->HasField(TEXT("private")) && O->GetBoolField(TEXT("private")))
            FBlueprintEditorUtils::SetBlueprintVariableMetaData(BP,Name,nullptr,TEXT("BlueprintPrivate"),TEXT("true"));
        if(O->HasField(TEXT("tooltip")))
            FBlueprintEditorUtils::SetBlueprintVariableMetaData(BP,Name,nullptr,TEXT("ToolTip"),S(O,TEXT("tooltip")));
    }
    if(Spec->TryGetArrayField(TEXT("interfaces"),Items)) for(auto V:*Items)
        if(!FBlueprintEditorUtils::ImplementNewInterface(BP,FTopLevelAssetPath(V->AsString()))) return TEXT("ERROR interface ")+V->AsString();
    if(Spec->TryGetArrayField(TEXT("components"),Items)) for(auto V:*Items)
    {
        J O=V->AsObject(); auto* C=Class(S(O,TEXT("class"))); if(!C) return TEXT("ERROR component class");
        auto* N=BP->SimpleConstructionScript->CreateNode(C,FName(*S(O,TEXT("name")))); BP->SimpleConstructionScript->AddNode(N);
    }
    FKismetEditorUtilities::CompileBlueprint(BP);
    TArray<UEdGraph*> NewGraphs;
    // 用编辑器自身的创建流程生成标准事件分发器，运行时不依赖本工具。
    if(Spec->TryGetArrayField(TEXT("dispatchers"),Items)) for(auto V:*Items)
    {
        J O=V->AsObject(); const FName Name(*S(O,TEXT("name")));
        FEdGraphPinType DelegateType; DelegateType.PinCategory=UEdGraphSchema_K2::PC_MCDelegate;
        if(!FBlueprintEditorUtils::AddMemberVariable(BP,Name,DelegateType)) return TEXT("ERROR dispatcher ")+Name.ToString();
        auto* G=FBlueprintEditorUtils::CreateNewGraph(BP,Name,UEdGraph::StaticClass(),UEdGraphSchema_K2::StaticClass());
        G->bEditable=false;
        const auto* K2=GetDefault<UEdGraphSchema_K2>();
        K2->CreateDefaultNodesForGraph(*G); K2->CreateFunctionGraphTerminators(*G,static_cast<UClass*>(nullptr));
        K2->AddExtraFunctionFlags(G,FUNC_BlueprintCallable|FUNC_BlueprintEvent|FUNC_Public);
        K2->MarkFunctionEntryAsEditable(G,true);
        for(UEdGraphNode* N:G->Nodes) if(auto* Entry=Cast<UK2Node_FunctionEntry>(N))
        {
            const TArray<TSharedPtr<FJsonValue>>* Params;
            if(O->TryGetArrayField(TEXT("inputs"),Params)) for(auto P:*Params)
                Entry->CreateUserDefinedPin(FName(*S(P->AsObject(),TEXT("name"))),Type(P->AsObject()),EGPD_Output);
        }
        BP->DelegateSignatureGraphs.Add(G);
    }
    if(Spec->TryGetArrayField(TEXT("functions"),Items)) for(auto V:*Items)
    {
        J O=V->AsObject(); UEdGraph* G=FBlueprintEditorUtils::CreateNewGraph(BP,FName(*S(O,TEXT("name"))),UEdGraph::StaticClass(),UEdGraphSchema_K2::StaticClass());
        FBlueprintEditorUtils::AddFunctionGraph<UClass>(BP,G,true,nullptr);
        UK2Node_FunctionEntry* Entry=nullptr; for(UEdGraphNode* N:G->Nodes) if(auto* E=Cast<UK2Node_FunctionEntry>(N)) Entry=E;
        const TArray<TSharedPtr<FJsonValue>>* Params;
        if(O->TryGetArrayField(TEXT("inputs"),Params)) for(auto P:*Params) Entry->CreateUserDefinedPin(FName(*S(P->AsObject(),TEXT("name"))),Type(P->AsObject()),EGPD_Output);
        if(O->TryGetArrayField(TEXT("outputs"),Params))
        {
            auto* R=Node<UK2Node_FunctionResult>(G); R->AllocateDefaultPins();
            for(auto P:*Params) R->CreateUserDefinedPin(FName(*S(P->AsObject(),TEXT("name"))),Type(P->AsObject()),EGPD_Input);
        }
        NewGraphs.Add(G);
    }
    FKismetEditorUtilities::CompileBlueprint(BP);
    const auto* Schema=GetDefault<UEdGraphSchema_K2>();
    if(Spec->TryGetArrayField(TEXT("graphs"),Items)) for(auto V:*Items)
    {
        J O=V->AsObject(); FString Name=S(O,TEXT("name"),TEXT("EventGraph")); UEdGraph* G=nullptr;
        TArray<UEdGraph*> All; BP->GetAllGraphs(All); for(auto* Candidate:All) if(Candidate->GetName()==Name) G=Candidate;
        if(!G) return TEXT("ERROR graph missing: ")+Name;
        TMap<FString,UEdGraphNode*> Nodes;
        for(UEdGraphNode* N:G->Nodes) { if(N->IsA<UK2Node_FunctionEntry>()) Nodes.Add(TEXT("entry"),N); if(N->IsA<UK2Node_FunctionResult>()) Nodes.Add(TEXT("result"),N); }
        const TArray<TSharedPtr<FJsonValue>>* Definitions;
        if(O->TryGetArrayField(TEXT("nodes"),Definitions)) for(auto NV:*Definitions)
        {
            J D=NV->AsObject(); FString Kind=S(D,TEXT("kind")), Id=S(D,TEXT("id")); UEdGraphNode* N=nullptr;
            UClass* Owner=Class(S(D,TEXT("owner"))); if(!Owner) Owner=BP->GeneratedClass;
            FName Member(*S(D,TEXT("member")));
            if(Kind==TEXT("call") || Kind==TEXT("message") || Kind==TEXT("array_call"))
            {
                UFunction* F=Owner->FindFunctionByName(Member); if(!F) return TEXT("ERROR function ")+Owner->GetName()+TEXT(".")+Member.ToString();
                UK2Node_CallFunction* C=Kind==TEXT("message")?Node<UK2Node_Message>(G):Kind==TEXT("array_call")?static_cast<UK2Node_CallFunction*>(Node<UK2Node_CallArrayFunction>(G)):Node<UK2Node_CallFunction>(G); C->SetFromFunction(F); N=C;
            }
            else if(Kind==TEXT("broadcast") || Kind==TEXT("bind"))
            {
                UK2Node_BaseMCDelegate* C=Kind==TEXT("broadcast")?static_cast<UK2Node_BaseMCDelegate*>(Node<UK2Node_CallDelegate>(G)):Node<UK2Node_AddDelegate>(G);
                if(S(D,TEXT("owner")).IsEmpty()) C->DelegateReference.SetSelfMember(Member); else C->DelegateReference.SetExternalMember(Member,Owner);
                N=C;
            }
            else if(Kind==TEXT("delegate")) {auto* C=Node<UK2Node_CreateDelegate>(G); C->SetFunction(Member); N=C;}
            else if(Kind==TEXT("result")) N=Node<UK2Node_FunctionResult>(G);
            else if(Kind==TEXT("get") || Kind==TEXT("set"))
            {
                UK2Node_Variable* C=Kind==TEXT("get")?static_cast<UK2Node_Variable*>(Node<UK2Node_VariableGet>(G)):static_cast<UK2Node_Variable*>(Node<UK2Node_VariableSet>(G));
                if(S(D,TEXT("owner")).IsEmpty()) C->VariableReference.SetSelfMember(Member); else C->VariableReference.SetExternalMember(Member,Owner); N=C;
            }
            else if(Kind==TEXT("event")) { auto* E=Node<UK2Node_Event>(G); E->EventReference.SetExternalMember(Member,Owner); E->bOverrideFunction=true; N=E; }
            else if(Kind==TEXT("key")) {auto* K=Node<UK2Node_InputKey>(G); K->InputKey=FKey(Member); N=K;}
            else if(Kind==TEXT("branch")) N=Node<UK2Node_IfThenElse>(G);
            else if(Kind==TEXT("sequence")) N=Node<UK2Node_ExecutionSequence>(G);
            else if(Kind==TEXT("self")) N=Node<UK2Node_Self>(G);
            else if(Kind==TEXT("cast")) {auto* C=Node<UK2Node_DynamicCast>(G); C->TargetType=Owner; N=C;}
            else if(Kind==TEXT("break")) {auto* B=Node<UK2Node_BreakStruct>(G); B->StructType=LoadObject<UScriptStruct>(nullptr,*S(D,TEXT("struct"))); N=B;}
            if(!N) return TEXT("ERROR unknown node: ")+Kind;
            N->NodePosX=D->HasField(TEXT("x"))?D->GetIntegerField(TEXT("x")):Nodes.Num()*280; N->NodePosY=D->HasField(TEXT("y"))?D->GetIntegerField(TEXT("y")):0;
            N->AllocateDefaultPins(); Nodes.Add(Id,N);
            // 多个返回节点让失败路径明确返回 false，避免共享临时变量被事件回调覆盖。
            if(Kind==TEXT("result"))
            {
                auto* R=CastChecked<UK2Node_FunctionResult>(N);
                if(!Nodes.Contains(TEXT("result"))) return TEXT("ERROR missing result signature");
                for(auto* P:Nodes[TEXT("result")]->Pins) if(P->Direction==EGPD_Input && P->PinType.PinCategory!=UEdGraphSchema_K2::PC_Exec)
                    R->CreateUserDefinedPin(P->PinName,P->PinType,EGPD_Input,false);
            }
            if(D->HasField(TEXT("comment"))) {N->NodeComment=S(D,TEXT("comment")); N->bCommentBubbleVisible=true;}
            const J* Defaults;
            if(D->TryGetObjectField(TEXT("defaults"),Defaults)) for(auto Pair:(*Defaults)->Values)
            {
                const FString Key(*Pair.Key);
                auto* P=Pin(N,Key,EGPD_Input); if(!P) return TEXT("ERROR default pin ")+Id+TEXT(".")+Key;
                Schema->TrySetDefaultValue(*P,Pair.Value->AsString());
            }
        }
        const TArray<TSharedPtr<FJsonValue>>* Links;
        if(O->TryGetArrayField(TEXT("links"),Links)) for(auto L:*Links)
        {
            auto A=L->AsArray(); FString From=A[0]->AsString(), To=A[2]->AsString();
            if(!Nodes.Contains(From)||!Nodes.Contains(To)) return TEXT("ERROR link node");
            auto* P=Pin(Nodes[From],A[1]->AsString(),EGPD_Output); auto* Q=Pin(Nodes[To],A[3]->AsString(),EGPD_Input);
            if(!P || !Q || !Schema->TryCreateConnection(P,Q))
            {
                FString Detail; for(auto* NP:Nodes[To]->Pins) Detail+=NP->PinName.ToString()+TEXT(",");
                return TEXT("ERROR link ")+From+TEXT(".")+A[1]->AsString()+TEXT(" -> ")+To+TEXT(".")+A[3]->AsString()+TEXT(" target pins: ")+Detail;
            }
        }
        // 连接对象引脚时引擎会清空尚未连接签名的回调；全部连线后再确认函数。
        if(O->TryGetArrayField(TEXT("nodes"),Definitions)) for(auto NV:*Definitions)
        {
            J D=NV->AsObject();
            if(S(D,TEXT("kind"))==TEXT("delegate"))
            {
                auto* C=CastChecked<UK2Node_CreateDelegate>(Nodes[S(D,TEXT("id"))]);
                C->SetFunction(FName(*S(D,TEXT("member")))); C->HandleAnyChangeWithoutNotifying();
            }
        }
    }
    FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);
    FCompilerResultsLog Log; FKismetEditorUtilities::CompileBlueprint(BP,EBlueprintCompileOptions::None,&Log);
    if(Log.NumErrors>0 || BP->Status==BS_Error) return TEXT("ERROR compile ")+Path;
    if(!UEditorAssetLibrary::SaveLoadedAsset(BP,false)) return TEXT("ERROR save ")+Path;
    return TEXT("OK ")+Path;
}
