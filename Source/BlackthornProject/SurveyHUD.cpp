#include "Explorer.h"
#include "Hollows.h"
#include "Async/ParallelFor.h"
#include "WyndSidearm.h"
#include "Camera/PlayerCameraManager.h"
#include "GroundsMode.h"
#include "Survey.h"
#include "Engine/Texture2D.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Engine/Font.h"

void ASurveyHUD::CreateRelief()
{
    // Bake the same terrain, forest, building plots and road clearances that
    // the walker sees. A single texture then serves both chart and minimap.
    constexpr int Side=896;
    // Stand and pasture colour vary over tens of metres. Sample those broad
    // features once per eight texels, keeping shorelines and streets sharp.
    constexpr int Step=8,Stride=Side/Step+1;
    TArray<FVector2D> Cover;
    Cover.Reserve(Stride*Stride);
    for(int I=0;I<Stride;I++)
    for(int J=0;J<Stride;J++)
    {
        const FVector2D P=Survey::FromUV({double(J*Step)/Side,double(I*Step)/Side});
        const double Grass=Survey::Fade(80.,-290.,P.X)*(.64+.5*Survey::Noise(P.X,P.Y,56.));
        Cover.Emplace(Survey::Canopy(FVector(P,0.)),Grass);
    }
    TArray<FColor> Data;
    Data.SetNumUninitialized(Side*Side);
    ParallelFor(TEXT("ChartPixels"),Side,8,[&](int Row)
    {
        const double X=Survey::Edge-(Row+.5)*1000./Side;
        const double Channel=Survey::Channel(X),Radius=Survey::Radius(X);
        for(int Col=0;Col<Side;Col++)
        {
            const double Y=(Col+.5)*1000./Side-Survey::Edge;
            const double Z=Survey::Elevation(X,Y);
            const double Bank=FMath::Abs(Y-Channel)-Radius;
            const double Detail=Survey::Noise(X,Y,3.);
            const double Ridge=Survey::Elevation(X+2.,Y-2.)-Survey::Elevation(X-2.,Y+2.);
            double Light=FMath::Clamp(.94+Z*.002+Ridge*.059+Detail*.13,.51,1.45);
            const double Level=FMath::Frac(FMath::Abs(Z)*.1);
            if(Level<.063 && FMath::Abs(Ridge)>.21) Light*=.76;
            const int Index=(Row/Step)*Stride+Col/Step;
            const double U=(Col%Step+.5)/Step,V=(Row%Step+.5)/Step;
            const FVector2D Field=FMath::Lerp(
                FMath::Lerp(Cover[Index],Cover[Index+1],U),
                FMath::Lerp(Cover[Index+Stride],Cover[Index+Stride+1],U),V);
            const double Wood=Field.X,Grass=Field.Y;
            Light*=1.-.19*Wood+.11*Wood*Detail;
            FColor Ink((81.+Grass*32.-Wood*38.)*Light,(84.+Grass*27.-Wood*14.)*Light,
                       (74.+Grass*5.-Wood*18.)*Light);
            if(Survey::Court(X,Y)) Ink=FColor(131,122,99);
            const double Road=Survey::RoadDistance(X,Y);
            if(Road<1.38) Ink=Road<.1?FColor(188,164,123):FColor(52,50,43);
            if(Bank<1.8)
            {
                const double Glint=Survey::Fade(-Radius,0.,Bank)*17.+Detail*12.;
                Ink=Bank>0.?FColor(31,45,44):FColor(30.+Glint,64.+Glint,79.+Glint);
            }
            if(Survey::InCastle(X,Y,2.))
            {
                // The castle has a square inner keep. The church has a long nave,
                // a transversal arm, and twin towers beside its west portal.
                const bool West=Y<0.;
                double Rim;
                if(West)
                {
                    const double A=FMath::Abs(X-258.),B=FMath::Abs(Y+167.);
                    Rim=FMath::Min(29.-A,39.-B);
                    Rim=FMath::Max(Rim,6.-FMath::Sqrt(FMath::Square(A-26.)+FMath::Square(B-37.)));
                    if(A<17. && B<18.) Rim=FMath::Min(17.-A,18.-B)-2.;
                    // The open scaffold projects from the west curtain.
                    const FVector Lip=Survey::Postern();
                    Rim=FMath::Max(Rim,FMath::Min(6.2-FMath::Abs(X-Lip.X),6.25-FMath::Abs(Y-Lip.Y+6.)));
                }
                else
                {
                    const double A=FMath::Abs(X-123.);
                    Rim=FMath::Max(FMath::Min(16.-A,44.-FMath::Abs(Y-185.)),
                                   FMath::Min(29.-A,10.-FMath::Abs(Y-194.)));
                    if(Y<157.) Rim=FMath::Max(Rim,FMath::Min(23.-A,8.-FMath::Abs(Y-149.)));
                }
                if(Rim>=-1.8) Ink=Rim<0.?FColor(32,31,27):Rim<2.?FColor(244,214,154):
                    (West?Y<-167.:X>123.)?FColor(183,157,112):FColor(133,110,80);
            }
            Data[Row*Side+Col]=Ink;
        }
    });
    // Highlight the walking circuit. Bridges span the river without a road
    // underneath, so their banks connect at the same stations as the deck.
    auto Stroke=[&](FVector2D A,FVector2D B,double Width,bool Bridge)
    {
        const FVector2D Delta=B-A;
        const double Span=Delta.SizeSquared();
        const int R=FMath::CeilToInt(Width+1.5);
        const FVector2D Start=Survey::ToUV(A.X,A.Y)*Side,End=Survey::ToUV(B.X,B.Y)*Side;
        const int LoX=FMath::Max(0,FMath::FloorToInt(FMath::Min(Start.X,End.X))-R);
        const int LoY=FMath::Max(0,FMath::FloorToInt(FMath::Min(Start.Y,End.Y))-R);
        const int HiX=FMath::Min(Side-1,FMath::CeilToInt(FMath::Max(Start.X,End.X))+R);
        const int HiY=FMath::Min(Side-1,FMath::CeilToInt(FMath::Max(Start.Y,End.Y))+R);
        for(int Row=LoY;Row<=HiY;Row++)
        for(int Col=LoX;Col<=HiX;Col++)
        {
            const FVector2D P=Survey::FromUV({(Col+.5)/Side,(Row+.5)/Side})-A;
            const double T=FMath::Clamp((P|Delta)/Span,0.,1.);
            const double Distance=(P-T*Delta).Size();
            if(Distance<=Width)
                Data[Row*Side+Col]=Bridge && Distance>Width-1.8?FColor(78,61,40):FColor(239,185,100);
        }
    };
    for(const auto& S:Survey::Streets())
        if(S.Type==Survey::Main) Stroke(FVector2D(S.A),FVector2D(S.B),2.55,false);
    Stroke({201.,-120.},{201.,-115.},1.9,false);
    Stroke({201.,-115.},{298.,-115.},1.9,false);
    Stroke({120.,-27.},{120.,47.},4.7,true);
    Stroke({-178.,-22.},{-178.,52.},5.6,true);
    // Paint each roof once, using the same oriented rectangle as its foundation.
    // This leaves the lanes and open ground legible for map travel.
    if (const auto* Mode=GetWorld()->GetAuthGameMode<AGroundsMode>())
    for(const auto& Plot:Mode->TownPlots())
    {
        const auto Pin=Survey::ToUV(Plot.Origin.X,Plot.Origin.Y)*Side;
        const int Radius=FMath::CeilToInt(FMath::Sqrt(Plot.HalfWidth*Plot.HalfWidth+
            Plot.HalfDepth*Plot.HalfDepth)*Side/(2.*Survey::Edge))+1;
        for(int Row=FMath::Max(0,int(Pin.Y)-Radius); Row<=FMath::Min(Side-1,int(Pin.Y)+Radius);Row++)
        for(int Col=FMath::Max(0,int(Pin.X)-Radius); Col<=FMath::Min(Side-1,int(Pin.X)+Radius);Col++)
        {
            auto Offset=Survey::FromUV({(Col+.5)/Side,(Row+.5)/Side})-FVector2D(Plot.Origin);
            double U=Offset.X*Plot.Face.X+Offset.Y*Plot.Face.Y;
            double V=Offset.X*Plot.Face.Y-Offset.Y*Plot.Face.X;
            double Rim=FMath::Min(Plot.HalfWidth-FMath::Abs(V),Plot.HalfDepth-FMath::Abs(U));
            if(Rim>=0.) Data[Row*Side+Col]=Rim<1.?FColor(46,42,39):(U>0.?FColor(167,142,104):FColor(123,103,82));
        }
    }
    Relief=UTexture2D::CreateTransient(Side,Side,PF_B8G8R8A8,NAME_None,
        TConstArrayView64<uint8>((const uint8*)Data.GetData(),Data.Num()*sizeof(FColor)));
    Relief->SRGB=true;
    Relief->UpdateResource();
}

void ASurveyHUD::DrawShot(const UWyndSidearm& Item,float FocalLength)
{
    if(!ShotGlow)
    {
        // Warm a single feathered brush at pickup, shared by all the glints
        // and streaks. No additional actors, lights or per-shot textures.
        constexpr int Side=64;
        TArray<FColor> Brush;
        Brush.Reserve(Side*Side);
        for(int Row=0;Row<Side;++Row)
        for(int Col=0;Col<Side;++Col)
        {
            const float R2=FMath::Square((Col+.5f)*2/Side-1)+FMath::Square((Row+.5f)*2/Side-1);
            const float Soft=FMath::Max(0.f,1.f-R2);
            Brush.Emplace(255,255,255,FMath::RoundToInt(255.f*Soft*Soft*Soft));
        }
        ShotGlow=UTexture2D::CreateTransient(Side,Side,PF_B8G8R8A8,NAME_None,
            TConstArrayView64<uint8>((const uint8*)Brush.GetData(),Brush.Num()*sizeof(FColor)));
        ShotGlow->UpdateResource();
    }
    const auto& Shot=Item.LastShot();
    const double Age=GetWorld()->GetTimeSeconds()-Shot.Time;
    if(Age<0. || Age>=.046 || !Shot.Index) return;
    const auto Pose=Item.FlashPose();
    const FVector2D Forward=Pose.Forward;
    if(Forward.IsNearlyZero()) return;
    const FVector2D Centre(Canvas->SizeX*.5,Canvas->SizeY*.5);
    const FVector2D Start=Centre+Pose.Lip*FocalLength;
    const double Tilt=FMath::RadiansToDegrees(FMath::Atan2(Forward.Y,Forward.X));
    const FVector End=Project(Shot.End);
    const FVector2D Delta=FVector2D(End)-Start;
    const double Span=FVector2D::DotProduct(Delta,Forward);
    const double Unit=FocalLength*.001;
    auto Glow=[&](FVector2D Pos,double W,double H,double Angle,FLinearColor Ink)
    {
        DrawTexture(ShotGlow,Pos.X-W*.5,Pos.Y-H*.5,W,H,0,0,1,1,Ink,BLEND_Translucent,
                    1.f,false,Angle,FVector2D(.5,.5));
    };
    // Show only the near end of the streak. The world impact caps its
    // travel, but must never drag it sideways during a turn or a kick.
    if(End.Z>0. && Span>12.*Unit)
    {
        const double Travel=1.-FMath::Square(1.-Age/.046);
        const double Reach=FMath::Min(104.*Unit,Span);
        const double Width=Reach*(.64-.42*Travel);
        const FVector2D At=Start+Forward*(Reach*(.36+.47*Travel));
        const double Across=FMath::Abs(FVector2D::CrossProduct(Delta,Forward));
        const double Visible=1.-FMath::SmoothStep(.35,1.4,Across/Span);
        const float Fade=Shot.Brightness*Visible*(1.-FMath::SmoothStep(.004,.046,Age));
        Glow(At,Width,5.6*Unit,Tilt,{1.f,.57f,.28f,.11f*Fade});
        Glow(At,Width,2.7*Unit,Tilt,{1.f,.77f,.46f,.26f*Fade});
        Glow(At+Forward*(.15*Width),.56*Width,2.2*Unit,Tilt,{1.f,.91f,.71f,.26f*Fade});
    }
    if(Age>=.041) return;
    const float Light=1.-FMath::SmoothStep(.004,.041,Age);
    const double Size=Unit*(Item.Selected()==Wynd::EItem::Rifle?1.08:Item.Selected()==Wynd::EItem::Compact?.89:.82);
    // Keep the bloom on the lip. Vary the two small tongues without
    // drawing random numbers from the scatter or sound streams.
    const double Flicker=FMath::Sin(Shot.Index*2.4);
    Glow(Start,62*Size,49*Size,Tilt,{1.f,.33f,.059f,.23f*Light});
    Glow(Start+Forward*(4.*Size),29*Size,16*Size,Tilt,{1.f,.53f,.15f,.76f*Light});
    for(int I=0;I<2;++I)
    {
        const double A=Tilt+(I?-57.:43.)+Flicker*21.,Rad=FMath::DegreesToRadians(A);
        const double Ray=(I?10.+3.*Flicker:13.-4.*Flicker)*Size;
        Glow(Start+FVector2D(FMath::Cos(Rad),FMath::Sin(Rad))*(Ray*.54),Ray*2.,6.*Size,A,
             {1.f,.51f,.13f,.52f*Light});
    }
    Glow(Start+Forward*(2.*Size),16*Size,10*Size,Tilt,{1.f,.93f,.74f,.96f*Light});
}

void ASurveyHUD::DrawSidearm(const UWyndSidearm& Item)
{
    const float S=FMath::Clamp(Canvas->SizeY/900.f,.8f,2.f);
    const float X=Canvas->SizeX*.5f,Y=Canvas->SizeY*.5f;
    const auto* Camera=GetOwningPlayerController()->PlayerCameraManager.Get();
    const float Fov=Camera?Camera->GetFOVAngle():77.f;
    const float FocalLength=X/FMath::Tan(FMath::DegreesToRadians(.5f*Fov));
    if(!Item.IsKnife()) DrawShot(Item,FocalLength);
    const FLinearColor Ivory(.97f,.9f,.76f),Gold(.88f,.64f,.34f),Dark(.005f,.006f,.009f,.75f);
    if(Item.Ready() && (Item.Remaining() || Item.IsKnife()))
    {
        const float Size=(Item.IsKnife()?1.2f:1.45f+Item.Pulse()*.5f)*S;
        DrawRect(Dark,X-Size-S,Y-Size-S,2*(Size+S),2*(Size+S));
        DrawRect(Ivory,X-Size,Y-Size,2*Size,2*Size);
        if(!Item.IsKnife())
        {
            // Project the same disc used by the shot, across resolutions.
            const float Gap=FMath::Max(5.f*S,FocalLength*Item.ReticleRadius());
            const float Length=7.f*S,Width=2.f*S;
            for(float Sign:{-1.f,1.f})
            {
                const float A=Sign>0.f?Gap:-Gap-Length;
                for(int Border=1;Border>=0;--Border)
                {
                    const auto Ink=Border?Dark:Ivory;
                    const float Pad=Border*S;
                    DrawRect(Ink,X+A-Pad,Y-.5f*Width-Pad,Length+2*Pad,Width+2*Pad);
                    DrawRect(Ink,X-.5f*Width-Pad,Y+A-Pad,Width+2*Pad,Length+2*Pad);
                }
            }
        }
    }
    UFont* Font=GEngine->GetMediumFont();
    auto Label=[&](const FString& Text,float Edge,float Mid,float Scale,FLinearColor Ink)
    {
        float W,H;
        GetTextSize(Text,W,H,Font,S*Scale);
        DrawText(Text,Ink,Edge-W,Mid-H*.5f,Font,S*Scale);
    };
    const float R=Canvas->SizeX-37*S,B=Canvas->SizeY-44*S;
    DrawRect(Dark,R-114*S,B-22*S,125*S,44*S);
    if(Item.IsKnife()) Label(TEXT("KNIFE"),R-21*S,B,1.2f,Ivory);
    else if(Item.Reloading()) Label(TEXT("RELOADING"),R-5*S,B,1.f,Gold);
    else
    {
        Label(FString::Printf(TEXT("%02d"),Item.Remaining()),R-54*S,B,1.85f,Item.Remaining()>2?Ivory:Gold);
        DrawLine(R-40*S,B+10*S,R-34*S,B-10*S,Gold,S);
        FVector2D Last(R-14*S,B);
        for(int I=1;I<=36;I++)
        {
            const float T=2.f*UE_PI*I/36.f;
            const FVector2D P(R-14*S+12*S*FMath::Sin(T),B+5*S*FMath::Sin(2*T));
            DrawLine(Last.X,Last.Y,P.X,P.Y,Ivory,1.7f*S);
            Last=P;
        }
    }
    float Edge=R;
    for(int I=Wynd::ItemCount-1;I>=0;--I)
    {
        const auto Type=Wynd::EItem(I);
        if(!Item.Owns(Type)) continue;
        Label(Wynd::Styles[I].Label,Edge,B-41*S,.94f,Item.Selected()==Type?Gold:Ivory);
        Edge-=92*S;
    }
    if(const float A=Item.Hint(); A>0.f)
    {
        DrawRect(FLinearColor(.005f,.006f,.009f,A*.6f),R-424*S,B-16*S,304*S,32*S);
        Label(Item.IsKnife()?TEXT("LMB   Slash       Q   Stow"):Wynd::Primary(Item.Selected())?
              TEXT("Hold LMB   Fire     R   Reload     Q   Stow"):TEXT("LMB   Fire       R   Reload       Q   Stow"),
              R-132*S,B,1.f,FLinearColor(.96f,.91f,.79f,A));
    }
}

void ASurveyHUD::DrawHUD()
{
    Super::DrawHUD();
    auto* PC=Cast<ARoamController>(GetOwningPlayerController());
    if (!PC || !PC->GetPawn() || !Canvas) return;
    const bool Full=PC->IsMapOpen();
    const bool Indoors=PC->Room()!=EOrraRoom::Outside;
    const bool Playing=!Full && !PC->IsSettingsOpen();
    const auto* Walker=Cast<AWalker>(PC->GetPawn());
    const auto* Item=Walker?Walker->HeldItem():nullptr;
    if(Playing && Item && Item->Drawn()) DrawSidearm(*Item);
    const int32 Slot=Playing?PC->PickupSlot():INDEX_NONE;
    const TCHAR* Prompt=Slot!=INDEX_NONE?Wynd::Styles[int32(Wynd::RackType(Slot))].Prompt:
        Playing?PC->InteractionPrompt():nullptr;
    if(Slot!=INDEX_NONE && Item && Wynd::Primary(Wynd::RackType(Slot)) && Item->Owns(Wynd::OtherPrimary(Wynd::RackType(Slot))))
        Prompt=Wynd::RackType(Slot)==Wynd::EItem::Rifle?TEXT("Swap SMG for suppressed AR"):TEXT("Swap AR for suppressed SMG");
    if(Prompt)
    {
        const float Unit=FMath::Clamp(Canvas->SizeY/900.f,.8f,2.f);
        const float X=Canvas->SizeX*.5f,Y=Canvas->SizeY*(PC->Riding()?.936f:.86f);
        UFont* Font=GEngine->GetMediumFont();
        float W,H;
        const FString Text=FString::Printf(TEXT("[ E ]    %s"),Prompt);
        GetTextSize(Text,W,H,Font,Unit);
        DrawRect(FLinearColor(.008f,.008f,.011f,.85f),X-W*.5f-16*Unit,Y-9*Unit,W+32*Unit,H+18*Unit);
        DrawText(Text,FLinearColor(.91f,.76f,.51f),X-W*.5f,Y,Font,Unit);
    }
    if (PC->IsSettingsOpen() || (!Full && (Indoors || !PC->IsMinimapVisible())))
    {
        DrawMist(PC->BoundaryMist(),PC->Controls().Sky);
        if (PC->IsSettingsOpen()) DrawSettings(*PC);
        return;
    }
    if (!Relief) CreateRelief();
    float W=Canvas->SizeX,H=Canvas->SizeY;
    // Size/S stays at least 518 px on the open map even in a narrow window.
    float S=Full?FMath::Min(2.6f,FMath::Min(W/832.f,H/720.f)):
        FMath::Clamp(FMath::Min(W/1280.f,H/720.f),.68f,2.3f);
    const FLinearColor Dark(.008f,.013f,.016f,.94f),Gold(.79f,.59f,.29f,1),Ivory(1,.9f,.67f,1);
    const FVector Position=PC->GetPawn()->GetActorLocation()/Survey::WorldScale;
    const auto UV=Survey::ToUV(Position.X,Position.Y);
    float Size=Full?FMath::Min(H*.72f,W*.84f):FMath::Min(146*S,H*.26f);
    float L=Full?(W-Size)*.5f:25*S, T=Full?(H-Size)*.5f:25*S;
    if (Full)
    {
        ChartOrigin=FVector2D(L,T);
        ChartSize=Size;
        DrawRect(FLinearColor(.003f,.006f,.009f,.83f),0,0,W,H);
    }
    auto Label=[&](const FString& Text,float X,float Y,float Scale,FLinearColor Ink)
    {
        UFont* Font=GEngine->GetMediumFont();
        float TW,TH;
        GetTextSize(Text,TW,TH,Font,Scale*S);
        DrawText(Text,Ink,X-TW*.5,Y-TH*.5,Font,Scale*S);
    };
    // The small chart follows the player, with a fixed north-up orientation.
    double Span=Full?1.:.34;
    double U=FMath::Clamp(UV.X-.5*Span,0.,1.-Span);
    double V=FMath::Clamp(UV.Y-.5*Span,0.,1.-Span);
    DrawRect(Dark,L-5*S,T-5*S,Size+10*S,Size+10*S);
    DrawRect(Gold,L-S,T-S,Size+2*S,Size+2*S);
    const bool Underground=!Full && Hollows::UnderHill(Position);
    if(Underground)
    {
        // Keep both loops visible and orient the underground chart to the
        // same north as the surface. The large chart keeps its travel pins.
        U=.023; V=.141; Span=.211;
        auto Mark=[&](const FVector& Pos)
        {
            const auto Pin=Survey::ToUV(Pos.X,Pos.Y);
            return FVector2D(L+(Pin.X-U)*Size/Span,T+(Pin.Y-V)*Size/Span);
        };
        DrawRect(FLinearColor(.014f,.020f,.021f),L,T,Size,Size);
        for(auto Pool:Hollows::Pools)
        {
            const auto Mid=Mark(FVector(Pool.N,Pool.E,Pool.Level));
            const float Radius=Pool.Radius*Size/(Span*1000.);
            DrawLine(Mid.X,Mid.Y-.4*Radius,Mid.X,Mid.Y+.4*Radius,FLinearColor(.07f,.26f,.32f),Radius*1.85f);
        }
        const auto& Paths=Survey::Hollows();
        for(int I=0;I<Paths.Num();++I)
        {
            const auto& Path=Paths[I];
            const FLinearColor Track=I>=6 && I<=8?FLinearColor(.31f,.72f,.75f):Gold;
            for(int J=1;J<Path.Num();++J)
            {
                const auto A=Mark(Path[J-1]),B=Mark(Path[J]);
                DrawLine(A.X,A.Y,B.X,B.Y,Track,2.35f*S);
            }
        }
        for(auto Mouth:{Paths[0][0],Paths[3].Last(),Paths[5].Last()})
        {
            const auto Pin=Mark(Mouth);
            DrawRect(Ivory,Pin.X-3*S,Pin.Y-3*S,6*S,6*S);
        }
    }
    else DrawTexture(Relief,L,T,Size,Size,U,V,Span,Span);
    if (Full)
    {
        Label(TEXT("G R E Y W A T E R    V A L E"),W*.5,T-55*S,1.59f,Ivory);
        Label(TEXT("BLACKTHORN      /      THE TWO BRIDGES WALK"),W*.5,T-26*S,.86f,Gold);
        const bool Bad=PC->RejectedUntil>GetWorld()->TimeSeconds;
        Label(Bad?TEXT("Choose open ground away from walls and trees"):TEXT("Click open ground or a gold destination to travel"),W*.5,T+Size+32*S,1.08f,Ivory);
        Label(TEXT("M   /   ESC    Close map           H    Toggle minimap           N    Cycle sky"),W*.5,T+Size+57*S,.86f,Gold);

        // Dock labels in clear margins of the chart. The leader ends track
        // the actual spawns, including the west end of the upper bridge.
        const FLinearColor Brass(.39f,.28f,.15f,1.f);
        FVector2D Cursor;
        const bool Pointing=PC->GetMousePosition(Cursor.X,Cursor.Y);
        auto Leader=[&](FVector2D Pin,FVector2D Centre,FLinearColor Ink)
        {
            DrawLine(Pin.X,Pin.Y,Centre.X,Centre.Y,Dark,3*S);
            DrawLine(Pin.X,Pin.Y,Centre.X,Centre.Y,Ink,S);
            DrawRect(Dark,Pin.X-4*S,Pin.Y-4*S,8*S,8*S);
            DrawRect(Ink,Pin.X-2.5*S,Pin.Y-2.5*S,5*S,5*S);
        };
        auto Destination=[&](const TCHAR* Name,FVector Point,FVector2D At,FBox2D& Bounds)
        {
            const FVector2D C=ChartOrigin+At*Size;
            const FVector2D Half(56*S,13*S);
            Bounds=FBox2D(C-Half,C+Half);
            const bool Hover=Pointing && Bounds.IsInside(Cursor);
            const FLinearColor Accent=Hover?Ivory:Gold;
            Leader(Survey::ToUV(Point.X*.01,Point.Y*.01)*Size+ChartOrigin,C,Accent);
            DrawRect(Accent,Bounds.Min.X,Bounds.Min.Y,2*Half.X,2*Half.Y);
            DrawRect(Hover?FLinearColor(.082f,.068f,.042f):Dark,Bounds.Min.X+S,Bounds.Min.Y+S,
                     2*Half.X-2*S,2*Half.Y-2*S);
            Label(Name,C.X,C.Y,1.f,Accent);
        };
        Destination(TEXT("Crown"),Survey::CrownSpawn(),{.262,.089},CrownLabel);
        Destination(TEXT("The Keep"),BlackKeep::Pin()*Survey::WorldScale,{.143,.252},KeepLabel);
        Destination(TEXT("Bell Hollows"),Survey::HollowSpawn(),{.138,.363},HollowLabel);
        Destination(TEXT("St Orra's"),Orra::Pin()*Survey::WorldScale,{.867,.378},OrraLabel);
        Destination(TEXT("Fir Wood"),Survey::ForestPin(),{.778,.089},ForestLabel);
        Destination(TEXT("The Ledge"),Survey::OverlookSpawn(),{.52,.089},OverlookLabel);
        Destination(TEXT("High Arch"),Survey::ArchSpawn(),{.423,.320},ArchLabel);
        Destination(TEXT("High Wynd"),Survey::WyndSpawn(),{.153,.514},WyndLabel);
        Destination(TEXT("Vesper Close"),Survey::TownPin(),{.846,.566},TownLabel);
        Destination(TEXT("South Ford"),Survey::FordPin(),{.57,.908},FordLabel);
        Destination(TEXT("Market Bridge"),Survey::MarketSpawn(),{.645,.773},GroundsLabel);

        const float Left=L+.047f*Size, Base=T+.945f*Size, Unit=.1f*Size;
        DrawRect(Dark,Left-6*S,Base-18*S,2*Unit+12*S,28*S);
        DrawRect(Ivory,Left,Base,Unit,4*S);
        DrawRect(Brass,Left+Unit,Base,Unit,4*S);
        Label(TEXT("200 m"),Left+Unit,Base-8*S,.79f,Ivory);
    }
    else
    {
        DrawRect(Dark,L-5*S,T+Size+4*S,Size+10*S,21*S);
        Label(TEXT("M  Map    H  Hide    Esc  Settings"),L+Size*.5,T+Size+14*S,.73f,Ivory);
    }
    DrawRect(Dark,L+Size*.5-11*S,T-7*S,22*S,20*S);
    Label(TEXT("N"),L+Size*.5,T+2*S,.92f,Gold);
    auto P=FVector2D(L+(UV.X-U)/Span*Size,T+(UV.Y-V)/Span*Size);
    FVector Horse;
    if(!Underground && PC->HorsePosition(Horse))
    {
        const auto Point=Survey::ToUV(Horse.X,Horse.Y);
        const FVector2D Pin(L+(Point.X-U)*Size/Span,T+(Point.Y-V)*Size/Span);
        const FLinearColor Jade(.27f,.94f,.81f);
        const FVector2D Inset((Full?51.:10.)*S,(Full?13.:10.)*S);
        const FVector2D Low=FVector2D(L,T)+Inset,High=FVector2D(L+Size,T+Size)-Inset;
        auto Inside=[&](FVector2D At)
        {
            return FVector2D(FMath::Clamp(At.X,Low.X,High.X),FMath::Clamp(At.Y,Low.Y,High.Y));
        };
        // Keep the marker and player arrow legible even while mounted.
        // The line ends on the true position. The badge is informational.
        FVector2D Centre=Inside(Pin);
        if(Full)
        {
            const FBox2D Reserved[]={CrownLabel,KeepLabel,HollowLabel,OrraLabel,ForestLabel,
                OverlookLabel,ArchLabel,WyndLabel,TownLabel,FordLabel,GroundsLabel};
            for(FVector2D Shift:{FVector2D(-52.,-36.),FVector2D(52.,-36.),FVector2D(-52.,36.),
                                 FVector2D(52.,36.),FVector2D(0.,-70.),FVector2D(0.,70.)})
            {
                Centre=Inside(Pin+Shift*S);
                const FBox2D Box(Centre-Inset,Centre+Inset);
                bool Busy=Box.ExpandBy(10.*S).IsInside(P) || Box.ExpandBy(5.*S).IsInside(Pin);
                for(const auto& Other:Reserved) Busy|=Box.ExpandBy(3.*S).Intersect(Other);
                if(!Busy) break;
            }
        }
        else if(FVector2D::Distance(P,Centre)<22.*S)
        {
            FVector2D Side=(Centre-P).GetSafeNormal();
            if(Side.IsNearlyZero()) Side=FVector2D(1.,0.);
            Centre=Inside(P+Side*(23.*S));
            if(FVector2D::Distance(P,Centre)<18.*S) Centre=Inside(P-Side*(23.*S));
        }
        const FVector2D Anchor(FMath::Clamp(Pin.X,double(L),double(L+Size)),
            FMath::Clamp(Pin.Y,double(T),double(T+Size)));
        DrawLine(Anchor.X,Anchor.Y,Centre.X,Centre.Y,Dark,3*S);
        DrawLine(Anchor.X,Anchor.Y,Centre.X,Centre.Y,Jade,1.15*S);
        DrawRect(Jade,Anchor.X-2*S,Anchor.Y-2*S,4*S,4*S);
        FVector2D Shoe=Centre;
        if(Full)
        {
            DrawRect(Jade,Centre.X-Inset.X,Centre.Y-Inset.Y,2*Inset.X,2*Inset.Y);
            DrawRect(Dark,Centre.X-Inset.X+S,Centre.Y-Inset.Y+S,2*(Inset.X-S),2*(Inset.Y-S));
            const FString Name=PC->Riding()?TEXT("Mounted"):
                FString::Printf(TEXT("Horse  %d m"),FMath::RoundToInt32(FVector::Dist2D(Position,Horse)));
            Label(Name,Centre.X+8*S,Centre.Y,.88f,Jade);
            Shoe.X-=37*S;
        }
        else DrawRect(Dark,Centre.X-9*S,Centre.Y-9*S,18*S,18*S);
        // Open heels, a rounded toe and a short calk on each heel.
        for(double Side:{-1.,1.})
        {
            FVector2D A=Shoe+FVector2D(Side*2.3,-4.8)*S;
            for(FVector2D B:{FVector2D(Side*4.5,-5.5),FVector2D(Side*5.3,1.),
                             FVector2D(Side*3.7,4.3),FVector2D(0.,5.6)})
            {
                B=Shoe+B*S;
                DrawLine(A.X,A.Y,B.X,B.Y,Jade,2.1f*S);
                A=B;
            }
        }
    }
    const double Theta=FMath::DegreesToRadians(PC->GetControlRotation().Yaw);
    auto Dir=FVector2D(FMath::Sin(Theta),-FMath::Cos(Theta))*S;
    auto Right=FVector2D(-Dir.Y,Dir.X);
    auto Tip=P+Dir*10.;
    for (int k=0;k<2;k++)
    for (int Side:{-1,1})
    {
        auto End=P-Dir*5.+Right*6.*Side;
        DrawLine(Tip.X,Tip.Y,End.X,End.Y,k?Ivory:Dark,(k?3:6)*S);
        DrawLine(P.X,P.Y,End.X,End.Y,k?Ivory:Dark,(k?3:6)*S);
    }
    DrawMist(PC->BoundaryMist(),PC->Controls().Sky);
}

void ASurveyHUD::DrawSettings(const ARoamController& PC)
{
    using Roam::EItem;
    using Roam::FPanel;
    const FPanel Panel(Canvas->SizeX,Canvas->SizeY);
    const float S = Panel.Scale, W = Panel.Width, H = Panel.Height, Pad = Panel.Inset;
    const FLinearColor Ink(.008f,.013f,.018f,.97f), Ivory(.99f,.91f,.75f), Gold(.83f,.58f,.27f);
    const FLinearColor Muted(.54f,.57f,.55f), Brass(.32f,.24f,.13f), Dark(.025f,.032f,.036f);
    auto Rect = [&](float X,float Y,float Width,float Height,FLinearColor Color)
    {
        DrawRect(Color,Panel.Left+S*X,Panel.Top+S*Y,S*Width,S*Height);
    };
    auto Line = [&](float X,float Y,float X2,float Y2,FLinearColor Color,float Thickness=1.f)
    {
        DrawLine(Panel.Left+X*S,Panel.Top+Y*S,Panel.Left+X2*S,Panel.Top+Y2*S,Color,Thickness*S);
    };
    auto Diamond = [&](float X,float Y,float R,FLinearColor Color)
    {
        Line(X-R,Y,X,Y-R,Color); Line(X,Y-R,X+R,Y,Color);
        Line(X+R,Y,X,Y+R,Color); Line(X,Y+R,X-R,Y,Color);
    };
    auto Label = [&](const FString& Text,float X,float Y,float Size,FLinearColor Color,float Anchor=.5f)
    {
        UFont* Font = GEngine->GetMediumFont();
        float TW,TH;
        GetTextSize(Text,TW,TH,Font,Size*S);
        DrawText(Text,Color,Panel.Left+S*X-TW*Anchor,Panel.Top+S*Y-TH*.5f,Font,Size*S);
    };

    // The view remains visible so the player can pick up where they left off.
    DrawRect(FLinearColor(.001f,.004f,.008f,.22f),0,0,Canvas->SizeX,Canvas->SizeY);
    Rect(-5,-5,W+10,H+10,FLinearColor(.001f,.003f,.006f,.55f));
    Rect(0,0,W,H,Brass);
    Rect(1,1,W-2,H-2,Ink);
    for(float Side : {-1.f,1.f})
    {
        const float X = Side<0?0.f:W;
        for(float Y : {0.f,H})
        {
            Line(X,Y,X-Side*26,Y,Gold);
            Line(X,Y,X,Y+(Y==0?26:-26),Gold);
        }
        const float Jewel = W*.5f + Side*106;
        Line(W*.5f + Side*Panel.Rail*.5f,44,Jewel+Side*5,44,Brass);
        Diamond(Jewel,44,4,Gold);
    }
    Label(TEXT("S E T T I N G S"),W*.5f,44,1.78f,Ivory);

    auto Slider = [&](EItem Row,const TCHAR* Caption,const FString& Value,const Roam::FSlider& Data)
    {
        const bool Selected = PC.Selection() == Row;
        const float Y = Panel.TrackY(Row), Length = Panel.Rail * Data.Fraction(), Knob = Pad + Length;
        const FLinearColor Accent = Selected?Gold:Muted;
        if(Selected)
        {
            Rect(Pad-16,Y-44,Panel.Rail+32,64,FLinearColor(.085f,.066f,.036f,.55f));
            Rect(Pad-16,Y-44,2,64,Gold);
        }
        Label(Caption,Pad,Y-24,1.31f,Ivory,0);
        Label(Value,W-Pad,Y-24,1.31f,Accent,1);
        Rect(Pad,Y-1,Panel.Rail,2,FLinearColor(.16f,.17f,.16f));
        Rect(Pad,Y-1,Length,2,Accent);
        Rect(Knob-6,Y-3,12,6,Ink);
        Diamond(Knob,Y,7,Accent);
        Diamond(Knob,Y,4,Accent);
        Rect(Knob-1.5f,Y-1.5f,3,3,Accent);
    };
    const Roam::FControls& Controls = PC.Controls();
    Slider(EItem::Sensitivity,TEXT("Mouse sensitivity"),FString::Printf(TEXT("%d%%"),Controls.Sensitivity.Value),Controls.Sensitivity);
    Slider(EItem::Speed,TEXT("Walking speed"),FString::Printf(TEXT("%.1f m/s"),Controls.Pace(false)*.01f),Controls.Speed);
    Label(FString::Printf(TEXT("Hold Shift to sprint at %.1f m/s"),Controls.Pace(true)*.01f),Pad,235,1.03f,Muted,0);

    const bool SkyFocus = PC.Selection() == EItem::Lighting;
    const float SkyY = Panel.SwitchTop + Panel.SwitchHeight*.5f;
    if (SkyFocus)
    {
        Rect(Pad-16,SkyY-30,Panel.Rail+32,60,FLinearColor(.085f,.066f,.036f,.55f));
        Rect(Pad-16,SkyY-30,2,60,Gold);
    }
    Label(TEXT("Sky"),Pad,SkyY,1.31f,Ivory,0);
    Rect(Pad+54,SkyY-10,22,20,Brass);
    Rect(Pad+55,SkyY-9,20,18,Dark);
    Label(TEXT("N"),Pad+65,SkyY,.95f,Gold);
    Rect(Panel.SwitchLeft,Panel.SwitchTop,Panel.Segment*3,Panel.SwitchHeight,SkyFocus?Gold:Brass);
    const TCHAR* Skies[] = {TEXT("Sunrise"),TEXT("Night"),TEXT("Overcast")};
    for (int I=0;I<3;I++)
    {
        const bool Active = int32(Controls.Sky)==I;
        const float X = Panel.SwitchLeft + Panel.Segment*I;
        Rect(X+1,Panel.SwitchTop+1,Panel.Segment-2,Panel.SwitchHeight-2,Active?Gold:Dark);
        Label(Skies[I],X+Panel.Segment*.5f,SkyY,1.04f,Active?Ink:Muted);
    }

    const float WeatherY = Panel.WeatherTop + Panel.SwitchHeight*.5f;
    const bool WeatherFocus = PC.Selection() == EItem::Weather;
    if (WeatherFocus)
    {
        Rect(Pad-16,WeatherY-29,Panel.Rail+32,58,FLinearColor(.085f,.066f,.036f,.55f));
        Rect(Pad-16,WeatherY-29,2,58,Gold);
    }
    Label(TEXT("Weather"),Pad,WeatherY,1.31f,Ivory,0);
    Rect(Panel.WeatherLeft,Panel.WeatherTop,Panel.WeatherSegment*3,Panel.SwitchHeight,WeatherFocus?Gold:Brass);
    const TCHAR* Choices[] = {TEXT("After rain"),TEXT("Light rain"),TEXT("Downpour")};
    for (int I=0;I<3;I++)
    {
        const float X = Panel.WeatherLeft + Panel.WeatherSegment*I;
        const bool Active = I==Controls.Rain;
        Rect(X+1,Panel.WeatherTop+1,Panel.WeatherSegment-2,Panel.SwitchHeight-2,Active?Gold:Dark);
        Label(Choices[I],X+Panel.WeatherSegment*.5f,WeatherY,1.04f,Active?Ink:Muted);
    }

    auto Button = [&](EItem Row,const TCHAR* Caption)
    {
        const float X = Panel.ButtonX(Row),Y = Panel.ButtonsTop, BW = Panel.ButtonWidth,BH = Panel.ButtonsHeight;
        const bool Selected = PC.Selection() == Row;
        const bool Primary = Row == EItem::Resume;
        Rect(X,Y,BW,BH,Selected||Primary?Gold:Brass);
        Rect(X+1,Y+1,BW-2,BH-2,Selected?Gold:(Primary?FLinearColor(.11f,.083f,.044f):Dark));
        Label(Caption,X+BW*.5f,Y+BH*.5f,1.17f,Selected?Ink:Ivory);
    };
    Button(EItem::Resume,TEXT("Resume"));
    Button(EItem::Reset,TEXT("Defaults"));
    Button(EItem::Quit,TEXT("Quit game"));
    Label(TEXT("Tab to select     /     Arrows to adjust     /     Esc to resume"),W*.5f,H-35,.96f,Muted);
}
