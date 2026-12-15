#include "Masonry.h"
#include "Workshop.h"
#include "Components/PointLightComponent.h"

namespace Masonry
{
    namespace
    {
        using Survey::WyndYaw;
        const V& D=Survey::WyndForward;
        const V& R=Survey::WyndRight;
        V At(double Along,double Right,double Height=0.)
        {
            return Survey::WyndBase+D*Along+R*Right+Z*Height;
        }
        constexpr int Ashlar=13, Wet=14, Brass=25, Granite=26;
        const FColor Grey(130,127,120), Coal(82,81,82), Honey(218,132,52);
        struct Street
        {
            AActor* Owner;
            FWorkshop& Kit;
            TArray<Survey::FTownPlot>& Plots;
            Batch Hard, Ornament, Glasswork, Guard;
            FRandomStream Seed{1624};

            void Light(V Point,float Power,float Radius,FLinearColor Tint=FLinearColor(1.f,.435f,.106f))
            {
                auto* L=NewObject<UPointLightComponent>(Owner);
                L->SetupAttachment(Owner->GetRootComponent());
                L->SetMobility(EComponentMobility::Movable);
                L->SetRelativeLocation(Point*100.);
                L->SetIntensityUnits(ELightUnits::Lumens);
                L->SetIntensity(Power);
                L->SetLightColor(Tint,false);
                L->SetSourceRadius(13.f);
                L->SetAttenuationRadius(Radius*100.);
                L->SetCastShadows(false);
                L->SetMaxDrawDistance(10800.f);
                L->SetMaxDistanceFadeRange(3100.f);
                L->SetVolumetricScatteringIntensity(.18f);
                L->RegisterComponent();
            }
            void Lantern(V P,double Scale,float Lumens)
            {
                Kit.Add(TEXT("Cresset"),P,WyndYaw,V(Scale));
                for(int I=0;I<8;I++)
                {
                    V Rib=P+(D*FMath::Cos(I*UE_PI*.25)+R*FMath::Sin(I*UE_PI*.25))*(.339*Scale);
                    Ornament.Rod(Rib+Z*.08*Scale,Rib+Z*.85*Scale,.016*Scale,.018*Scale,Iron,Carved,5);
                }
                Glasswork.Rod(P+Z*(.1*Scale),P+Z*(.84*Scale),.298*Scale,.335*Scale,Honey,15,8);
                Light(P+Z*(.46*Scale),Lumens,7.25f);
            }
            void Inn()
            {
                const V Wall=At(6.4,-3.1,.107);
                Hard.Block(Wall-R*4.04-Z*1.1,D*5.01,R*4.,12.47,Grey,Ashlar);
                Plots.Add({Wall-R*4.,R,5.,4.});
                Kit.Add(TEXT("MoonInn"),Wall,WyndYaw+90.);
                Kit.Add(TEXT("Crescent"),Wall+D*.44+R*1.21+Z*3.71,WyndYaw+180.);
                V Table=Wall+R*.966-D*.12;
                Kit.Add(TEXT("Supper"),Table,WyndYaw+90.);
                Guard.Block(Table,D*1.01,R*.53,.91,Stone);
                V Wick=Table+Z*1.108;
                Glasswork.Rod(Wick,Wick+Z*.035,.013,.022,Honey,15,7);
                Glasswork.Rod(Wick+Z*.035,Wick+Z*.105+D*.014,.022,.001,Honey,15,7);
                Light(Wick+Z*.05,18.f,1.31f);
                Light(Wall+D*2.18+R*.76+Z*1.5,131.f,4.6f);
                const V Hook=Wall-D*.9+R*.593+Z*2.14;
                Lantern(Hook,.57,206.f);
                Ornament.Rod(Hook+Z*.88,Hook+Z*.88-R*.78,.034,.046,Iron,Carved);
                Ornament.Rod(Hook+Z*.88,Hook+Z*.57-R*.67,.024,.034,Iron,Carved);
                // Keep the glass behind the metal cames on the three sides of the oriel.
                V Pane[]={Wall+D*.29,Wall-D*.47+R*1.08,Wall-D*2.73+R*1.08,Wall-D*3.49};
                for(int I=0;I<3;I++)
                {
                    V A=Pane[I]-R*.014, B=Pane[I+1]-R*.014;
                    Glasswork.Quad(A+Z*4.69,B+Z*4.69,B+Z*6.59,A+Z*6.59,Honey,23);
                }
                for(auto H:{FVector2D(.92,2.56),FVector2D(4.69,6.59)})
                {
                    V A=Wall+D*1.36+R*.025,B=A+D*1.76;
                    Glasswork.Quad(A+Z*H.X,B+Z*H.X,B+Z*H.Y,A+Z*H.Y,FColor(173,110,58),23);
                }
                Ornament.Block(Wall-D*2.4+R*.24,D*1.17,R*.29,.146,Stone,Wet);
                for(double H:{.02,3.52,7.07,10.83})
                    Ornament.Block(Wall+Z*H-R*.058,D*5.08,R*.147,.18,Stone,Carved);
                for(int I=-2;I<=2;I++)
                {
                    V P=Wall+D*(I*1.95);
                    Ornament.Block(P+Z*7.29,D*.084,R*.146,3.62,Bark,20);
                    Kit.Add(TEXT("ArchFrame"),P+Z*7.92,WyndYaw+90.,V(.8,.91,.44));
                }
            }

            void Post(V A,double H=1.16)
            {
                Ornament.Block(A,D*.204,R*.204,H,Stone,Carved);
                for(double K:{.0,H-.24,H-.095})
                    Ornament.Block(A+Z*K,D*.259,R*.259,.115,Trim,Carved);
                Ornament.Round(A+Z*H,.167,.097,Coal,Carved,8);
            }
            void Rail(V A,V B)
            {
                V Delta=B-A, U=Delta.GetSafeNormal(), N=Z^U;
                int Count=FMath::Max(1,FMath::RoundToInt(Delta.Size()/2.4));
                for(int J=0;J<Count;J++)
                {
                    const V Mid=A+Delta*((J+.5)/Count);
                    Kit.Add(TEXT("WyndRail"),Mid,U.Rotation().Yaw-90.,V(1.,Delta.Size()/(2.4*Count),1.));
                    if(J && J%2==0) Post(A+Delta*(J/double(Count)));
                }
                Guard.Block((A+B)*.5,U*(Delta.Size()*.5),N*.14,2.5,Stone);
            }
            void Crossing()
            {
                constexpr double Span=.84, Deck=5.58*Span;
                V Q=At(20.,-2.16);
                Kit.Add(TEXT("WyndArch"),Q,WyndYaw+180.,V(1.,Span,Span));
                Glasswork.Rod(Q+Z*(6.19*Span)+D*.065,Q+Z*(6.19*Span)+D*.069,.735*Span,0.,Honey,23,48);
                Light(Q+Z*(6.25*Span)-D*.54,9.f,1.8f);
                Guard.Block(Q+D+Z*(Deck-.5),D*1.02,R*(5.4*Span),.5,Stone);
                for(double S:{-1.,1.})
                {
                    V Pier=Q+R*(S*4.22*Span);
                    Guard.Block(Pier+D,D*1.03,R*(1.2*Span),Deck,Stone);
                    Guard.Block(Q+D+Z*Deck+D*.94*S,D*.095,R*(5.43*Span),2.5,Stone);
                    V Foot=Pier-D*.56;
                    Post(Foot,1.42);
                    Lantern(Foot+Z*1.524,.47,190.f);
                }
                // A raised landing and steps on the right, then a return stair
                // beyond the arch reaches the walk on top of the vault.
                Hard.Block(At(8.25,4.75,-7.),D*2.25,R*2.31,7.89,Stone,13);
                for(int I=0;I<5;I++)
                    Hard.Block(At(4.18+.4*I,4.75,-1.1),D*.206,R*2.31,1.278+I*.178,Grey,Wet);
                Rail(At(6.,2.44,.89),At(10.5,2.44,.89));
                Rail(At(6.,7.06,.89),At(10.5,7.06,.89));
                Rail(At(10.5,2.44,.89),At(10.5,7.06,.89));
                Post(At(6.,2.44,.89));
                Post(At(10.5,2.44,.89));
                Post(At(6.,7.06,.89));
                Lantern(At(10.5,2.44,2.14),.41,103.f);
                const V Mast=At(5.97,4.51,.89);
                Ornament.Round(Mast,.057,4.41,Iron,Carved,9);
                Ornament.Rod(Mast+Z*4.41,Mast+Z*4.77,.116,0.,Trim,Brass,8);
                Kit.Add(TEXT("Banner"),Mast-R*.55+Z*3.51,WyndYaw+180.);
                Rail(At(10.51,2.44),At(19.94,1.83));
                Rail(At(-16.,2.44),At(3.96,2.44));
                Post(At(4.,2.44));
                Hard.Block(At(21.,2.47,-8.),D*1.01,R*1.09,8.+Deck,Stone,13);
                for(double H:{.14,Deck-.4,Deck-.17})
                    Ornament.Block(At(21.,2.47,H),D*1.11,R*1.17,.14,Trim,Carved);
                Kit.Add(TEXT("ArchFrame"),At(19.96,2.66,.44),WyndYaw+180.,V(.73,.81,.69));
                Ornament.Block(At(19.97,2.66,.42),D*.047,R*.436,3.034,Coal,Carved);
                Rail(At(20.,2.34,Deck),At(20.,3.56,Deck));
                for(int I=0;I<32;I++)
                {
                    V P=At(22.185+I*.37,2.47);
                    double H=(31-I)*Deck/32.;
                    Hard.Block(P-Z*9.,D*.187,R*1.09,9.+H,Grey,Wet);
                    for(double S:{1.,-1.})
                    {
                        V Edge=P+R*1.055*S+Z*H;
                        Ornament.Block(Edge,D*.188,R*.13,.88,Stone,13);
                        Ornament.Block(Edge+Z*.88,D*.19,R*.167,.13,Trim,Wet);
                        Guard.Block(Edge,D*.19,R*.13,2.38,Stone);
                    }
                }
                Rail(At(20.,3.56,Deck),At(22.,3.56,Deck));
                Guard.Block(At(21.,-6.64,Deck),D*1.04,R*.1,2.6,Stone);
            }
            // Individual setts on the approach, with eased lips above a single
            // smooth collision plane. Leave shallow dark joints for the water.
            void Paving()
            {
                Hard.Block(At(11.,-3.3,-1.2),D*26.,R*5.74,1.2,Coal,21);
                Hard.Block(At(29.5,4.14,-14.),D*7.5,R*1.7,14.,Stone,21);
                for(int J=0;J<104;J++)
                {
                    double X0=J*.244-1.;
                    double Y0=-5.53-.21*(J%2);
                    while(Y0<2.38)
                    {
                        double W=Seed.FRandRange(.29,.49);
                        double A=FMath::Min(2.39-Y0,W)*.5-.005;
                        if(A<.036) break;
                        const V P=At(X0,Y0+A,Seed.FRandRange(.017,.037));
                        const int G=Seed.RandRange(84,122);
                        FColor Tint(G+4,G,G-2);
                        const V Points[]={D*.119+R*(A-.029),D*.087+R*A,-D*.089+R*A,-D*.119+R*(A-.031),
                            -D*.119-R*(A-.031),-D*.09-R*A,D*.09-R*A,D*.119-R*(A-.025)};
                        V Rim[8], Inner[8];
                        for(int K=0;K<8;K++)
                        {
                            V U=Points[K]*Seed.FRandRange(.96,1.017);
                            Rim[K]=P+U-Z*.041;
                            Inner[K]=P+U*.904+Z*Seed.FRandRange(-.004,.004);
                        }
                        for(int K=0;K<8;K++)
                        {
                            int L=(K+1)%8;
                            Ornament.Quad(Rim[K],Rim[L],Inner[L],Inner[K],Tint,Granite);
                            Ornament.Triangle(Inner[K],Inner[L],P,Tint,Granite);
                        }
                        Y0+=W;
                    }
                }
                for(int I=0;I<44;I++)
                {
                    double X0=-2.7+I*.52;
                    double Edge=.04-1.39*Survey::Fade(9.,17.,X0);
                    Hard.Block(At(X0,-2.54+Edge,-.023),D*.258,R*.817,.13,Stone,Wet);
                    Ornament.Block(At(X0,-1.61+Edge,-.023),D*.255,R*.113,.149,Grey,Wet);
                }
            }
            // Closed slate-roofed houses frame the arch and step down into the valley.
            void House(V P,V F,double Width,double H,bool Fine)
            {
                const V T=Z^F, U=F*3.52, W=T*Width, E=P+Z*H;
                const FColor Rock(Seed.RandRange(97,136),114,109);
                Plots.Add({P-U,F,Width,3.52});
                Hard.Block(P-U-Z*9.,U,W,H+9.,Rock,13);
                V Ridge=E+Z*(Width*1.29);
                for(double S:{-1.,1.})
                {
                    V J=E+W*S, G=J+T*S*.23-Z*.26;
                    Ornament.Quad(G+F*.28,Ridge+F*.28,Ridge-U*2.07,G-U*2.07,Slate,Roof);
                    Ornament.Rod(G+F*.28,Ridge+F*.28,.115,.115,Coal,Carved,6);
                    Ornament.Block(J-Z*(H+2.),T*.24,F*.16,H+2.,Stone,13);
                    for(int I=0;I<int((H-.35)/3.);I++)
                    {
                        V Pane=E+W*S*.47+F*.024-Z*(2.68+I*3.);
                        bool Lit=Seed.FRand()<.4;
                        V End=T*.53, Top=Z*1.65;
                        (Lit?Glasswork:Ornament).Quad(Pane-End,Pane+End,Pane+End+Top,Pane-End+Top,
                            Lit?FColor(216,122,52):Glass,Lit?23:Carved);
                        Ornament.Block(Pane-Z*.12,F*.19,T*.72,.14,Trim,Carved);
                        Ornament.Block(Pane,F*.061,T*.038,1.66,Bark,Wood);
                        if(Fine) Kit.Add(TEXT("ArchFrame"),Pane,F.Rotation().Yaw,V(.88,.86,.38));
                    }
                }
                Ornament.Triangle(E-W,E+W,Ridge,Rock,Ashlar);
                Ornament.Block(E-Z*.224,W,F*.183,.25,Stone,Carved);
                V Stub=Ridge-F*4.+W*.415;
                Ornament.Block(Stub-Z*2.8,F*.43,T*.36,3.55,Grey,Ashlar);
                Ornament.Block(Stub+Z*.74,F*.52,T*.44,.18,Trim,Carved);
                if(Fine)
                {
                    Kit.Add(TEXT("Skyline"),Ridge+F*.23);
                    for(double Ht=3.;Ht<H;Ht+=3.)
                        Ornament.Block(P+Z*Ht,W,F*.12,.16,Stone,Carved);
                    Ornament.Block(P+F*.045,F*.07,T*.81,2.56,Bark,20);
                    Kit.Add(TEXT("Portal"),P,F.Rotation().Yaw,V(.41,.43,.37));
                    const V Hook=P+F*.52+T*1.56+Z*2.11;
                    Lantern(Hook,.44,137.f);
                    Ornament.Rod(Hook+Z*.61,Hook+Z*.61-F*.58,.039,.039,Iron,Carved,6);
                    Ornament.Rod(Hook+Z*.61,Hook+Z*.27-F*.57,.024,.029,Iron,Carved,6);
                }
            }
            void Quarter()
            {
                House(At(-2.54,-3.06),R,3.93,10.,true);
                House(At(15.69,-4.99),R,4.27,13.,true);
                House(At(25.72,-5.79),R,3.73,10.,true);
                House(At(33.25,-6.42),R,3.79,12.7,true);
                for(int I=0;I<14;I++)
                {
                    const V Base=At(29.33+I*.372,-1.888,-.18);
                    const double H=.18+.163*(I+1);
                    Hard.Block(Base,D*.187,R*2.27,H,Grey,Wet);
                    Ornament.Block(Base+Z*(H-.05)-D*.18,D*.046,R*2.28,.046,Trim,Carved);
                }
                Hard.Block(At(35.84,-1.888,-.18),D*1.32,R*2.28,2.46,Stone,Wet);
                House(At(37.12,-2.82,2.28),-D,3.72,8.17,true);
                const V Window=At(37.04,-2.82,11.97);
                Kit.Add(TEXT("GuildRose"),Window,WyndYaw+180.,V(.54));
                Glasswork.Rod(Window,Window-D*.015,1.02,0.,Honey,23,40);
                Light(At(32.,-1.88,3.61),354.f,6.3f);
                for(double S:{-1.,1.})
                {
                    V Start=At(29.16,-1.88+S*2.18);
                    Lantern(Start+Z*.993,.48,154.f);
                    Lantern(Start+D*5.21+Z*3.27,.48,146.f);
                    for(int J=0;J<=7;J++)
                        Post(Start+D*(J*.744)+Z*(J*.326),.88);
                    Ornament.Rod(Start+Z*.88,Start+Z*3.16+D*5.21,.098,.098,Stone,Carved,8);
                }
                // Stepped row of gables below the rail, with space for a lane behind.
                for(int J=0;J<8;J++)
                {
                    V P=At(-12.+J*8.48,18.8+Seed.FRandRange(-1.67,1.8));
                    P.Z=Survey::Highland(P.X,P.Y);
                    House(P,-R,Seed.FRandRange(3.25,4.18),Seed.FRandRange(7.6,11.7),false);
                }
            }
        };
    }

    void HighWynd(AActor* Owner,UMaterialInterface* Surface,UMaterialInterface* Lit,
        FWorkshop& Kit,TArray<Survey::FTownPlot>& Plots)
    {
        Street Row{Owner,Kit,Plots};
        Row.Paving();
        Row.Inn();
        Row.Crossing();
        Row.Quarter();
        Row.Hard.Submit(Owner,Surface,true);
        Row.Ornament.Submit(Owner,Surface,false);
        Row.Glasswork.Submit(Owner,Lit,false,false);
        Row.Guard.Submit(Owner,Surface,true,false,false,true);
    }
}
