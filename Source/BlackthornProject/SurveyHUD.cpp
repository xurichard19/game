#include "Explorer.h"
#include "GroundsMode.h"
#include "Survey.h"
#include "Engine/Texture2D.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "Engine/Font.h"

void ASurveyHUD::CreateRelief()
{
    constexpr int Side=640;
    TArray<FColor> Data;
    Data.SetNumUninitialized(Side*Side);
    for (int Row=0;Row<Side;Row++)
    for (int Col=0;Col<Side;Col++)
    {
        auto P=Survey::FromUV({(Col+.5)/Side,(Row+.5)/Side});
        const double X=P.X,Y=P.Y;
        double Z=Survey::Elevation(X,Y);
        double Light=Survey::Elevation(X+3,Y-3)-Z;
        double Tint=Survey::Noise(X,Y,23.)*6+Survey::Noise(X,Y,3.)*6;
        double Shade=FMath::Clamp(1.03+Z*.009+Light*.14+Tint*.009,.38,1.63);
        if (FMath::Frac(FMath::Abs(Z)/5.)<.055 && FMath::Abs(Z)>.5) Shade*=.77;
        const bool Town=Survey::InBurgh(X,Y);
        if (!Town && P.Size()>262 && Survey::Noise(X,Y,128.)>(.44-.61*Survey::Fade(180,650,P.Size()))) Shade*=.65;
        FColor Ink=FColor(57*Shade,75*Shade,68*Shade);
        if (Survey::Path(X,Y)>.18) Ink=FColor(180,157,114);
        if (Survey::InCanal(X,Y)) Ink=FColor(64,113,139);
        if (Survey::Court(X,Y)) Ink=FColor(131,126,105);
        if (Survey::InCastle(X,Y,2)) Ink=FColor(35,33,34);
        if (Survey::InCastle(X,Y)) Ink=FColor(217,201,159);
        if (Survey::InCitadel(X,Y)) Ink=FColor(164,149,119);
        // At this scale the stair is just over one texel wide. Emphasise its
        // outline so the route remains legible on the moving chart.
        if (Y>=105.-Survey::StairLength && Y<=105. && FMath::Abs(X-150.)<6.)
            Ink=FMath::Abs(X-150.)<3. ? FColor(250,217,152) : FColor(39,35,34);
        Data[Row*Side+Col]=Ink;
    }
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

void ASurveyHUD::DrawHUD()
{
    Super::DrawHUD();
    auto* PC=Cast<ARoamController>(GetOwningPlayerController());
    if (!PC || !PC->GetPawn() || !Canvas) return;
    if (PC->IsSettingsOpen())
    {
        DrawSettings(*PC);
        return;
    }
    const bool Full=PC->IsMapOpen();
    if (!Full && !PC->IsMinimapVisible()) return;
    if (!Relief) CreateRelief();
    float W=Canvas->SizeX,H=Canvas->SizeY;
    float S=FMath::Clamp(FMath::Min(W/1280.f,H/720.f),.68f,2.3f);
    const FLinearColor Dark(.008f,.013f,.016f,.94f),Gold(.79f,.59f,.29f,1),Ivory(1,.9f,.67f,1);
    auto UV=Survey::ToUV(PC->GetPawn()->GetActorLocation().X*.01,PC->GetPawn()->GetActorLocation().Y*.01);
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
    DrawTexture(Relief,L,T,Size,Size,U,V,Span,Span);
    if (Full)
    {
        Label(TEXT("B L A C K T H O R N    P R O J E C T"),W*.5,T-54*S,1.48f,Ivory);
        Label(TEXT("CITADEL AND GROUNDS     /     1 KM"),W*.5,T-26*S,.86f,Gold);
        const bool Bad=PC->RejectedUntil>GetWorld()->TimeSeconds;
        Label(Bad?TEXT("Choose open ground away from walls and trees"):TEXT("Click open ground or a gold destination to travel"),W*.5,T+Size+32*S,1.08f,Ivory);
        Label(TEXT("M   /   ESC    Close map           H    Toggle minimap           N    Day / Night"),W*.5,T+Size+57*S,.86f,Gold);
        auto Mark=[&](const TCHAR* Name,double X,double Y,float Width)
        {
            auto Pos=Survey::ToUV(X,Y)*Size+ChartOrigin;
            DrawRect(Dark,Pos.X-Width*.5*S,Pos.Y-10*S,Width*S,20*S);
            Label(Name,Pos.X,Pos.Y,.95f,Ivory);
        };
        Mark(TEXT("The Keep"),64,0,86);
        Mark(TEXT("East Ridge"),-193,235,93);
        Mark(TEXT("South Road"),-315,48,102);
        // Keep all landing points visible while separating the two high terraces.
        auto Destination=[&](const TCHAR* Name,FVector Point,FVector2D Offset,FBox2D& Bounds)
        {
            const FVector2D Pin=Survey::ToUV(Point.X*.01,Point.Y*.01)*Size+ChartOrigin;
            const FVector2D Centre=Pin+Offset*S;
            const FVector2D Half(61*S,12*S);
            Bounds=FBox2D(Centre-Half,Centre+Half);
            DrawLine(Pin.X,Pin.Y,Centre.X,Centre.Y,Gold,S);
            DrawRect(Gold,Pin.X-2*S,Pin.Y-2*S,4*S,4*S);
            DrawRect(Gold,Bounds.Min.X,Bounds.Min.Y,2*Half.X,2*Half.Y);
            DrawRect(Dark,Bounds.Min.X+S,Bounds.Min.Y+S,2*Half.X-2*S,2*Half.Y-2*S);
            Label(Name,Centre.X,Centre.Y,1.f,Gold);
        };
        Destination(TEXT("C   Crown"),Survey::CrownSpawn(),FVector2D(-48.,-76.),CrownLabel);
        Destination(TEXT("B   Overlook"),Survey::OverlookSpawn(),FVector2D(29.,-37.),OverlookLabel);
        Destination(TEXT("G   Grounds"),Survey::SpawnAt(Survey::StartNorth,Survey::StartEast),FVector2D(0.,37.),GroundsLabel);
        Destination(TEXT("T   Old Town"),Survey::TownPin(),FVector2D(-27.,30.),TownLabel);
        Destination(TEXT("V   High Wynd"),Survey::WyndSpawn(),FVector2D(0.,37.),WyndLabel);
        Destination(TEXT("F   Fir Wood"),Survey::ForestPin(),FVector2D(-11.,-34.),ForestLabel);
    }
    else
    {
        DrawRect(Dark,L-5*S,T+Size+4*S,Size+10*S,21*S);
        Label(TEXT("M  Map    H  Hide    Esc  Settings"),L+Size*.5,T+Size+14*S,.73f,Ivory);
    }
    DrawRect(Dark,L+Size*.5-11*S,T-7*S,22*S,20*S);
    Label(TEXT("N"),L+Size*.5,T+2*S,.92f,Gold);
    auto P=FVector2D(L+(UV.X-U)/Span*Size,T+(UV.Y-V)/Span*Size);
    double Theta=FMath::DegreesToRadians(PC->GetControlRotation().Yaw);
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
    Label(TEXT("Time of day"),Pad,SkyY,1.31f,Ivory,0);
    Rect(Pad+111,SkyY-10,22,20,Brass);
    Rect(Pad+112,SkyY-9,20,18,Dark);
    Label(TEXT("N"),Pad+122,SkyY,.95f,Gold);
    Rect(Panel.SwitchLeft,Panel.SwitchTop,Panel.Segment*2,Panel.SwitchHeight,SkyFocus?Gold:Brass);
    for (int I=0;I<2;I++)
    {
        const bool Active = Controls.bNight == bool(I);
        const float X = Panel.SwitchLeft + Panel.Segment*I;
        const FLinearColor Mark = Active?Ink:Muted;
        Rect(X+1,Panel.SwitchTop+1,Panel.Segment-2,Panel.SwitchHeight-2,Active?Gold:Dark);
        Label(I?TEXT("Night"):TEXT("Day"),X+Panel.Segment*.5f+10,SkyY,1.18f,Mark);
        // A crescent and a rayed sun keep the two states distinct at a glance.
        const float CX = X + 28.f;
        for (int J=-6;J<=6;J++)
        {
            const float Half = FMath::Sqrt(42.25f-J*J);
            if (I)
            {
                const float Cut = FMath::Sqrt(FMath::Max(0.f,39.f-(J+2)*(J+2)));
                const float Right = Cut>0 ? FMath::Clamp(3.5f-Cut,-Half,Half) : Half;
                Rect(CX-Half,SkyY+J,Half+Right,1.1f,Mark);
            }
            else if (FMath::Abs(J)<=3)
            {
                const float Radius = FMath::Sqrt(15.f-J*J);
                Rect(CX-Radius,SkyY+J,2*Radius,1.1f,Mark);
            }
        }
        if (!I) for (int J=0;J<8;J++)
        {
            const float A=J*UE_PI*.25f, DX=FMath::Cos(A), DY=FMath::Sin(A);
            Line(CX+DX*5,SkyY+DY*5,CX+DX*8,SkyY+DY*8,Mark,1.3f);
        }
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
