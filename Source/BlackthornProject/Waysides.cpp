#include "Masonry.h"
#include "Workshop.h"
#include "Math/RotationMatrix.h"

namespace Masonry
{
// Small outfield structures have no graded apron. Pick a surviving section
// of bank for the wall, then fit its broken stones to the actual triangles.
void FVale::Waysides(TArray<Survey::FTownPlot>& GroundPlans)
{
    FRandomStream Scatter(19007);
    const int HousesBefore=GroundPlans.Num();
    auto Clear=[&](V P,double Gap)
    {
        if(Survey::RoadDistance(P.X,P.Y)<Gap+.45 || Survey::RiverDistance(P.X,P.Y)<Gap+4.) return false;
        for(const auto& Lot:GroundPlans)
        {
            const V D=P-Lot.Origin;
            if(FMath::Abs(D|Lot.Face)<Lot.HalfDepth+Gap+1.45 &&
               FMath::Abs(D|(Z^Lot.Face))<Lot.HalfWidth+Gap+1.45) return false;
        }
        return true;
    };
    // Leave a low fringe of collapsed masonry, moss and seed heads against
    // the foot of standing walls. Pin each fragment separately on the slope.
    auto Skirt=[&](V A,V B,double Radius,int Count)
    {
        for(int I=0; I<Count; ++I)
        {
            V P=FMath::Lerp(A,B,Scatter.FRand())+V(Scatter.FRandRange(-.51,.51),Scatter.FRandRange(-.51,.51),0.)*Radius;
            V Up;
            P.Z=Understory::FloorAt(P.X,P.Y,&Up);
            if(Up.Z<.68 || Survey::RoadDistance(P.X,P.Y)<.66) continue;
            const FRotator Frame=FRotationMatrix::MakeFromZX(Up,FRotator(0.,Scatter.FRandRange(0.,360.),0.).Vector()).Rotator();
            const double R=Scatter.FRandRange(.55,1.29)*Radius;
            if(I%4==0)
                Kit.Slope(I%8?TEXT("MossRockA"):TEXT("MossRockB"),P-Z*(.083*R),Frame,V(.41,.31,.32)*R);
            else
                Kit.Slope(I%3==0?TEXT("ValeHeather"):TEXT("ValeBent"),P-Z*.034,Frame,V(.92,.91,.83)*R);
        }
    };
    int Gables=0,Gates=0,Marches=0;
    auto Remnant=[&](V Centre,double Yaw,bool Chapel)
    {
        const V F=FRotator(0.,Yaw,0.).Vector(),S=Z^F;
        const double End=Chapel?3.26:2.31,Back=Chapel?4.95:3.17;
        // Search within this particular knoll. Prefer the requested aspect,
        // with enough soil beneath both the short and long wall returns.
        V P=V::ZeroVector;
        double Best=UE_BIG_NUMBER;
        for(int I=-5;I<=5;++I)
        for(int J=-5;J<=5;++J)
        {
            V A=Centre+V(I*1.63,J*1.63,0.);
            if(!Clear(A,Chapel?6.7:4.65)) continue;
            double Low=UE_BIG_NUMBER,High=-UE_BIG_NUMBER;
            for(double X0:{-Back,0.,1.25})
            for(double Y0:{-End,0.,End})
            {
                const V Q=A+F*X0+S*Y0;
                const double H=Understory::FloorAt(Q.X,Q.Y);
                Low=FMath::Min(Low,H);
                High=FMath::Max(High,H);
                if(Survey::Canopy(Q)>.15) High=UE_BIG_NUMBER;
            }
            const double Cost=High-Low+.034*(I*I+J*J);
            if(High-Low>(Chapel?3.83:3.08) || Cost>=Best) continue;
            Best=Cost;
            A.Z=High-.21;
            P=A;
        }
        if(Best==UE_BIG_NUMBER) return;
        ++Gables;
        GroundPlans.Add({P-F*(Back*.5-.6),F,End+.45,Back*.5+.74});
        Kit.Add(Chapel?TEXT("ValeBellGable"):TEXT("ValeLintKiln"),P,Yaw);
        auto Block=[&](V Q,double D,double W,double H)
        {
            Blockers.Block(Q-Z*4.5,F*D,S*W,4.5+H,Stone);
        };
        Block(P,Chapel?.51:.41,End+.294,Chapel?7.4:3.46);
        if(Chapel)
        {
            // One votive on the sill, sheltered by the broken jamb.
            const V Sill=P+F*.417-S*1.048+Z*1.759;
            Kit.Add(TEXT("WyndLantern"),Sill,Yaw-17.,V(1.18));
            Lights.Add(Sill+Z*.245);
        }
        else
        {
            Block(P+F*.713,.344,1.08,1.45);
            Block(P-F*.76,.34,.907,3.96);
        }
        for(double Side:{-1.,1.})
        {
            const double Length=Chapel?(Side<0.?4.73:3.06):(Side<0.?2.84:1.94);
            const V Corner=P+S*(Side*End);
            Block(Corner-F*(.46+Length*.5),Length*.5,Chapel?.32:.27,Chapel?3.65:2.04);
            if(Chapel) Block(P+S*(Side*3.023)+F*.887,.51,.491,4.2);
            const V Toe=Corner+S*(Side*.59);
            Skirt(Toe+F*.54,Toe-F*(Length+1.),1.27,29);
            Skirt(Corner-F*(Length+.54),Corner-F*(Length+.96)-S*(Side*1.77),1.06,19);
            if(Chapel || Side<0.)
                Kit.Add(TEXT("WyndIvy"),Corner+F*(Chapel?.598:.47)+Z*(Chapel?3.77:2.46),
                        Yaw,V(.86,.69,Chapel?1.31:.86));
        }
        Skirt(P+F*1.21-S*End,P+F*1.21+S*End,.95,38);
        UE_LOG(LogTemp,Display,TEXT("VALE_OUTFIELD %s %s"),Chapel?TEXT("Chapel"):TEXT("Kiln"),*P.ToString());
    };
    Remnant({-255.,-214.,0.},112.,true);
    Remnant({-290.,-292.,0.},69.,false);
    Remnant({-364.,237.,0.},-49.,false);

    // Farm boundaries and pilgrims' marks share a surveyed roadside origin.
    // Choose the outside of the bend and slide along the verge until the
    // post holes sit on one bank, with no corner crossing the shoulder.
    auto Verge=[&](V Guide,bool Gate)
    {
        const Survey::FStreet* Nearest=nullptr;
        double Best=UE_BIG_NUMBER;
        V Foot;
        for(const auto& Street:Survey::Streets())
        {
            if(Street.Type!=Survey::Cart && Street.Type!=Survey::Trail && Street.Type!=Survey::Ledge) continue;
            const V A=Street.A*V(1.,1.,0.),B=Street.B*V(1.,1.,0.);
            const V Q=FMath::ClosestPointOnSegment(Guide,A,B);
            const double D=V::DistSquared2D(Q,Guide);
            if(D<Best) { Nearest=&Street; Best=D; Foot=Q; }
        }
        if(!Nearest) return;
        const V T=(Nearest->B-Nearest->A).GetSafeNormal2D();
        const V F=((Z^T)|(Guide-Foot))>0.?(T^Z):(Z^T);
        const V S=Z^F;
        const double Scale=Scatter.FRandRange(.86,1.08);
        for(int I=0;I<18;++I)
        {
            const double Shift=(I%2?-1.:1.)*((I+1)/2)*1.45;
            V P=Foot-F*(Nearest->Half+(Gate?2.28:1.51))+T*Shift;
            if(!Clear(P,Gate?1.61:1.02) || Survey::Canopy(P)>.14) continue;
            V Up;
            P.Z=Understory::FloorAt(P.X,P.Y,&Up);
            if(Up.Z<(Gate?.96:.88)) continue;
            if(Gate)
            {
                const V U=P-S*1.79*Scale,W=P+S*1.79*Scale;
                if(!Clear(U,.74) || !Clear(W,.74)) continue;
                const double A=Understory::FloorAt(U.X,U.Y),B=Understory::FloorAt(W.X,W.Y);
                if(FMath::Abs(A-B)>.36 || FMath::Abs(.5*(A+B)-P.Z)>.14) continue;
                P.Z=FMath::Max(P.Z,FMath::Max(A,B)-.07);
                Kit.Add(TEXT("ValeFieldGate"),P,F.Rotation().Yaw,V(Scale));
                Blockers.Block(P-Z*.55,F*.224,S*(2.04*Scale),.55+1.412*Scale,Stone);
                for(double Sign:{-1.,1.})
                {
                    const V Corner=P+S*(Sign*1.93*Scale);
                    V Base=Corner;
                    Base.Z=Understory::FloorAt(Base.X,Base.Y);
                    const int Length=Sign>0.?3:2;
                    for(int K=0;K<Length;++K)
                    {
                        V End=Base+(S*Sign-F*(.16+.17*K)).GetSafeNormal()*2.29;
                        End.Z=Understory::FloorAt(End.X,End.Y);
                        if(!Clear(End,.45) || FMath::Abs(End.Z-Base.Z)>.74) break;
                        const V Mid=(Base+End)*.5;
                        if(Survey::RoadDistance(Mid.X,Mid.Y)<.88 ||
                           FMath::Abs(Mid.Z-Understory::FloorAt(Mid.X,Mid.Y))>.17) break;
                        const V Run=End-Base;
                        Kit.Slope(TEXT("ValeHurdle"),Mid,FRotationMatrix::MakeFromYZ(Run,Z).Rotator(),
                                  V(1.,Run.Size()/2.28,1.));
                        const V Across=(Z^Run).GetSafeNormal2D();
                        Blockers.Block(Mid-Z*.54,-Across*.109,Run.GetSafeNormal2D()*1.16,1.57,Stone);
                        Skirt(Base,End,.92,11);
                        Base=End;
                    }
                    Skirt(Corner,Corner+S*(Sign*2.35)-F*.46,1.18,21);
                }
                GroundPlans.Add({P,F,2.12*Scale,.42});
                ++Gates;
            }
            else
            {
                const V Face=FRotator(0.,Scatter.FRandRange(-36.,36.),0.).RotateVector(F);
                Kit.Add(TEXT("ValeMarch"),P,Face.Rotation().Yaw,V(Scale));
                Blockers.Block(P-Z*.5,F*(.533*Scale),S*(.53*Scale),.5+1.96*Scale,Stone);
                GroundPlans.Add({P,F,.86,.86});
                Skirt(P-S*.96,P+S*.96,.91,15);
                ++Marches;
            }
            return;
        }
    };
    for(V Guide:{V(-318,-184,0),V(-400,-156,0),V(-172,-347,0),V(-355,245,0),
                 V(-291,390,0),V(-179,297,0),V(-264,-289,0),V(-328,216,0)})
        Verge(Guide,true);
    for(V Guide:{V(-283,-256,0),V(-262,-177,0),V(-375,-170,0),V(-198,-422,0),
                 V(164,-363,0),V(240,-370,0),V(312,-286,0),V(-348,-87,0),
                 V(-245,239,0),V(-410,406,0),V(44,330,0),V(96,273,0)})
        Verge(Guide,false);
    UE_LOG(LogTemp,Display,TEXT("VALE_OUTFIELD %d remnants, %d gates, %d crosses, %d ground plans"),
           Gables,Gates,Marches,GroundPlans.Num()-HousesBefore);
}
}
