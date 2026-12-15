#include "Masonry.h"
#include "Workshop.h"
#include "Survey.h"
#include "Math/RotationMatrix.h"

// Broad canopy from the survey with irregular lower margins in the cold
// gullies. Open both approaches to the upper bridge and the cliff stair.
double Survey::Canopy(FVector P)
{
    const double A=P.X,B=P.Y;
    const double Ward=FMath::Max(FMath::Abs(A-228.)-102.,FMath::Abs(B+163.)-102.);
    const double Town=FMath::Max(FMath::Abs(A+37.)-228.,FMath::Abs(B-2.)-267.);
    // Keep the outer edge bare on both sides of the gorge. The crest
    // must read against the sky when viewed from below the rock shelf.
    const double LedgeGap=FMath::Max(FMath::Abs(A-213.)-39.,FMath::Abs(B-49.)-96.);
    const double Fringe=FMath::Min3(Ward,Town,LedgeGap);
    if(Fringe<=0.) return 0.;
    auto Bell=[&](double U,double W,double Depth,double Width)
    {
        return FMath::Exp(-FMath::Square((A-U)/Depth)-FMath::Square((B-W)/Width));
    };
    const double Crag=FMath::Max(Bell(172.,-175.,213.,152.),Bell(135.,160.,127.,125.));
    const double Banks=.90*Fade(168.,403.,A)+.95*Fade(230.,411.,B)*Fade(-127.,91.,A)
        +.68*Fade(252.,484.,-B)*Fade(-412.,34.,A)+.52*Bell(44.,-319.,162.,74.)
        +.64*Bell(334.,105.,115.,147.)+.48*Bell(74.,373.,315.,182.);
    const double Scar=.35*Noise(A,B,65.)+.21*Noise(A,B,23.)+.14*Noise(A,B,185.);
    const double FirWood=Fade(72.,27.,FVector::Dist2D(P,FVector(289.,160.,0.)));
    // A belt of woodland climbs behind the lower pasture. Cut four irregular
    // fingers into the cropped grass, preserving the long view up the river.
    const double Southern=.86*Fade(432.,593.,-A)+.65*Bell(-358.,-348.,67.,88.)
        +.67*Bell(-314.,325.,74.,58.)+.54*Bell(-407.,109.,56.,46.)+.57*Bell(-309.,-77.,57.,37.);
    return Fade(0.,36.,Fringe)*FMath::Max(FirWood,FMath::Clamp(Banks+Southern+Scar-.13-.71*Crag,0.,1.));
}

namespace Masonry
{
    namespace Understory
    {
        using Survey::Fade;
        using Survey::Noise;
        constexpr int TreeBark=10, Foliage=11, FieldStone=17;
        constexpr double Circle=UE_DOUBLE_PI*2.;

        V Radial(double Angle)
        {
            return V(FMath::Cos(Angle),FMath::Sin(Angle),0);
        }

        // A clump may straddle a sharp fold between triangles. Seat its outer
        // roots as well as the centre, or skip a drop too wide for this plant.
        bool Seat(V& Centre,const FMatrix& Frame,double Along,double Across,double Limit)
        {
            const V A=Frame.GetUnitAxis(EAxis::X)*Along,B=Frame.GetUnitAxis(EAxis::Y)*Across;
            double Gap=0.;
            for(const V& Offset:{A,-A,B,-B})
            {
                const V Edge=Centre+Offset;
                Gap=FMath::Max(Gap,Edge.Z-FloorAt(Edge.X,Edge.Y));
            }
            if(Gap>Limit) return false;
            Centre.Z-=Gap;
            return true;
        }

        // Consecutive rings share vertices along curved branches and stones.
        void Stitch(Batch& Mesh,int Sides)
        {
            const int Start=Mesh.Pos.Num()-Sides*2;
            for(int I=0;I<Sides;I++)
            {
                int A=Start+I, B=Start+(I+1)%Sides;
                Mesh.Indices.Append({A,A+Sides,B,B,A+Sides,B+Sides});
            }
        }

        struct Flora
        {
            FRandomStream Rng;
            Batch* CrownLeaves=nullptr;
            explicit Flora(int Seed):Rng(Seed) {}
            double Unit() { return Rng.FRand(); }
            double Range(double A,double B) { return A+(B-A)*Unit(); }

            // Bottom-centred branch texture. Each spray has its own outward angle
            // and a dark root, so a hedge catches a soft rim of light at the tips.
            void Spray(Batch& Sprays,V Stem,V Growth,double Width,FColor Tip)
            {
                const V Axis=Growth.GetSafeNormal();
                V Across=(Axis^Rng.VRand()).GetSafeNormal();
                if(Across.IsNearlyZero()) Across=(Axis^X).GetSafeNormal();
                const V Edge=Across*(.5*Width);
                V N=(Growth^Edge).GetSafeNormal();
                if(N.Z<0.) N*=-1.;
                N=(N*.47+Z*.7).GetSafeNormal();
                const FColor Shadow(Tip.R*6/10,Tip.G*6/10,Tip.B*6/10);
                const int32 I=Sprays.Push(Stem+Growth-Edge,N,Tip,0,0.);
                Sprays.Push(Stem+Growth+Edge,N,Tip,1,0.);
                Sprays.Push(Stem+Edge,N,Shadow,1,1.);
                Sprays.Push(Stem-Edge,N,Shadow,0,1.);
                Sprays.Indices.Append({I,I+2,I+1,I,I+3,I+2});
            }

            // A lobed trunk that narrows and bends along a continuous centre line.
            void Limb(Batch& Mesh,V Base,V Aim,double Length,double Radius,int Depth,FColor BarkTint)
            {
                int Sides=Depth>3?9:(Depth>1?5:3);
                int Steps=Depth>2?6:3;
                V Lateral=(Aim^Y).GetSafeNormal();
                V Bend=Rng.VRand()*.32+V(.035,-.018,.16);
                const V Bias=Rng.VRand()*Range(.07,.14);
                double Phase=Circle*Unit();
                V Point=Base, Tangent=Aim, SideRoot=Base;
                for(int J=0;J<=Steps;J++)
                {
                    const double T=double(J)/Steps;
                    const double Wave=FMath::Sin(T*5.);
                    Point=Base+Length*(Aim*T+Bend*T*T+Bias*Wave*T);
                    Tangent=(Aim+Bend*(2.*T)+Bias*(Wave+5.*T*FMath::Cos(5.*T))).GetSafeNormal();
                    Lateral=(Lateral-Tangent*(Tangent|Lateral)).GetSafeNormal();
                    V Up=Tangent^Lateral;
                    const double Thickness=FMath::Max(.011,Radius*(1.-T*(Depth==0?.76:.46)));
                    for(int I=0;I<Sides;I++)
                    {
                        double A=Circle*I/Sides;
                        V Normal=Lateral*FMath::Cos(A)+Up*FMath::Sin(A);
                        Mesh.Push(Point+Normal*Thickness*(1.+.12*FMath::Cos(3.*A+Phase+T)),Normal,BarkTint,TreeBark);
                    }
                    if(J) Stitch(Mesh,Sides);
                    if(J==Steps/2) SideRoot=Point;
                }

                if(Depth>0)
                {
                    V Fork=Lateral*FMath::Cos(Phase)+(Tangent^Lateral)*FMath::Sin(Phase);
                    // Progressively smaller offsets and a lighter crown at the tips.
                    V Leader=(Tangent+Fork*.19+Z*.17).GetSafeNormal();
                    V Secondary=(Aim*.59-Fork*.63+Z*.24).GetSafeNormal();
                    Limb(Mesh,Point-Leader*Radius*.12,Leader,Length*Range(.62,.79),Radius*.63,Depth-1,BarkTint);
                    Limb(Mesh,SideRoot,Secondary,Length*Range(.54,.88),Radius*.54,Depth-1,BarkTint);
                    if(Depth>=2)
                    {
                        V Third=(Tangent*.52+(Tangent^Fork)*.61+Z*.18).GetSafeNormal();
                        Limb(Mesh,Point-Third*Radius*.28,Third,Length*Range(.48,.72),Radius*.49,Depth-2,BarkTint);
                    }
                    return;
                }

                // Sheltered trees retain clusters of russet-green leaves.
                // Exposed boles have lost all but a few to the prevailing wind.
                if(CrownLeaves)
                {
                    const double Size=FMath::Clamp(Length*1.25,.39,1.03);
                    const int Tint=Rng.RandRange(145,214);
                    for(int I=0;I<7;++I)
                    {
                        V Dir=(Tangent*.45+Rng.VRand()+Z*.18).GetSafeNormal();
                        Spray(*CrownLeaves,FMath::Lerp(Point,SideRoot,Unit()),Dir*Size,
                              Size*Range(.72,1.17),FColor(Tint,Tint-17,Tint-42));
                    }
                }
                for(int I=0;I<2;I++)
                {
                    V A=I?Point:SideRoot;
                    V Axis=(Tangent*.76+Rng.VRand()*.72+Z*.2).GetSafeNormal();
                    V Tip=A+Axis*Length*Range(.35,.66);
                    Mesh.Triangle(A-Lateral*.014,A+Lateral*.014,Tip,BarkTint,TreeBark);
                    if(Unit()<.10)
                    {
                        V Stem=Axis*Range(.064,.13), Span=Lateral*Range(.024,.052);
                        V Side=Rng.VRand()*.041;
                        Mesh.Triangle(A,A+Stem-Span,A+Stem+Span,FColor(151,72,38),Foliage);
                        Mesh.Triangle(A,A+Side-Z*.076,A-Side-Z*.087,FColor(126,69,24),Foliage);
                    }
                }
            }

            void Oak(Batch& Solid,Batch& Branches,double A,double B,double H,bool Close)
            {
                V P(A,B,FloorAt(A,B)-.11);
                const double R=H*Range(.023,.036);
                const double Twist=Range(.42,1.06);
                const double Heading=Range(0.,Circle);
                V Lean=Radial(Heading)*R*.84;
                int Tone=Rng.RandRange(70,91);
                FColor WoodTone(Tone,Tone-8,Tone-14);
                // Flare the bole into anchored roots, then taper towards the crown.
                V Last=P;
                constexpr int Sides=20;
                for(int J=0;J<=12;J++)
                {
                    double T=double(J)/12., Radius=R*(1.-.77*T+.95*FMath::Exp(-T*20.));
                    Last=P+Z*(H*.57*T-.43)+Lean*T+V(.18*FMath::Sin(7.*T),R*.42*FMath::Sin(10.*T),0);
                    for(int I=0;I<Sides;I++)
                    {
                        double HeadingAt=Circle*I/Sides;
                        V Face=Radial(HeadingAt);
                        double Flute=1.+(.09+.12*FMath::Exp(-T*10.))*FMath::Sin(HeadingAt*6.+Twist*T*3.);
                        Solid.Push(Last+Face*Radius*Flute,Face,WoodTone,TreeBark);
                    }
                    if(J) Stitch(Solid,Sides);
                    if(J>3 && (Close || J%2==0))
                    {
                        double Elev=Range(.46,.85)+T*.19;
                        V Aim=(Radial(Heading+J*2.399)+Z*Elev).GetSafeNormal();
                        double Length=H*Range(.151,.226);
                        Limb(Branches,Last,Aim,Length,Radius*.61,Close?4:3,WoodTone);
                    }
                }
                Limb(Branches,Last-Z*.06,(Z+Lean*.24).GetSafeNormal(),H*.147,R*.28,Close?4:3,WoodTone);
                for(int I=0;I<7;I++)
                {
                    V D=Radial(Heading+I*2.399);
                    V Foot=P+D*R*Range(2.2,4.6);
                    Foot.Z=FloorAt(Foot.X,Foot.Y)-.09;
                    Branches.Rod(P+Z*.79,Foot,R*.59,.042,WoodTone,TreeBark,6);
                }
            }

            // Overlap a loose core of upright branches with a second ring
            // of splayed, wind-combed tips instead of enclosing the shrub in a shell.
            void Bush(Batch& Sprays,V P,double D,double W,double Height,int Count)
            {
                const int Tone=Rng.RandRange(167,210);
                const double Start=Circle*Unit();
                for(int K=0;K<Count;K++)
                {
                    V Face=Radial(Start+K*2.39996+Range(-.24,.24));
                    V Reach(Face.X*D,Face.Y*W,0.);
                    double Rad=FMath::Sqrt(Unit());
                    V Stem=P+Reach*(Rad*.47);
                    Stem.Z=FloorAt(Stem.X,Stem.Y)-.065;
                    V Growth=Reach*(Rad*.65)+Z*(Height*Range(.83,1.18)*(1.-.28*Rad*Rad));
                    const int Tint=Tone+Rng.RandRange(-15,30);
                    Spray(Sprays,Stem,Growth,FMath::Min((D+W)*.67,Height)*Range(.67,1.08),FColor(Tint,Tint,Tint-21));
                }
            }

            // Turf grows in runners. A dark base on each tapered blade
            // holds the shadows even after the smaller instanced plants fade out.
            void Grass(Batch& Mesh,V P,V Normal,double H,double Heath)
            {
                const int Tone=Rng.RandRange(72,109);
                const int Straw=FMath::RoundToInt(Heath*32.);
                const FColor Blade(Tone-19+Straw,Tone,Tone-43);
                const FColor Tip(Tone+Straw,Tone+15,Tone-25);
                const V Wind(.26,.11,0.);
                for(int I=0;I<5;I++)
                {
                    const V D=Radial(Circle*Unit());
                    const V Toe=P+(D-Z*((D|Normal)/Normal.Z))*Range(.01,.13)-Z*.058;
                    const V Wide=(Z^D)*Range(.004,.012);
                    const V Reach=Z*(H*Range(.68,1.25)), Bend=(D*Range(.16,.63)+Wind)*H;
                    const V Mid=Toe+Reach*.67+Bend*.27;
                    int A=Mesh.Push(Toe-Wide,Z,FColor(41,46,24),Foliage);
                    Mesh.Push(Toe+Wide,Z,FColor(41,46,24),Foliage);
                    Mesh.Push(Mid+Wide*.75,Z,Blade,Foliage);
                    Mesh.Push(Mid-Wide*.75,Z,Blade,Foliage);
                    Mesh.Push(Toe+Reach+Bend,Z,Tip,Foliage);
                    Mesh.Indices.Append({A,A+2,A+1,A,A+3,A+2,A+3,A+4,A+2});
                }
            }
        };

        // Keep gardens and inhabited plots clear without scanning every house for
        // every stem. Two-metre cells have an extra half diagonal of clearance.
        struct GardenMask
        {
            static constexpr int Side=501;
            TArray<uint8> Occupied;
            static int Cell(double Coord)
            {
                return FMath::Clamp(FMath::RoundToInt((Coord+Survey::Edge)*.5),0,Side-1);
            }
            void Reserve(V Origin,V Face,double Depth,double Width,uint8 Mask=1)
            {
                const double R=Depth+Width;
                const V Across=Z^Face;
                for(int I=Cell(Origin.X-R);I<=Cell(Origin.X+R);I++)
                for(int J=Cell(Origin.Y-R);J<=Cell(Origin.Y+R);J++)
                {
                    const V D=V(2.*I-Survey::Edge,2.*J-Survey::Edge,0.)-Origin;
                    if(FMath::Abs(D|Face)<Depth && FMath::Abs(D|Across)<Width)
                        Occupied[I*Side+J]|=Mask;
                }
            }
            GardenMask(const TArray<Survey::FTownPlot>& Plots,const FWorkshop& Kit)
            {
                Occupied.SetNumZeroed(Side*Side);
                for(const auto& Plot:Plots)
                    Reserve(Plot.Origin,Plot.Face,Plot.HalfDepth+4.,Plot.HalfWidth+4.);
                // Raised stairs, revetments and their turrets have no house
                // plot. Use the actual wall runs including pitch and corner cuts.
                for(const TCHAR* Name:{TEXT("ValeWall"),TEXT("ValeWallHigh")})
                if(const auto* Walls=Kit.Models.Find(FName(Name)))
                for(const auto& Wall:*Walls)
                {
                    const V Axis=Wall.GetScaledAxis(EAxis::X);
                    Reserve(Wall.GetLocation()*.01,Axis.GetSafeNormal2D(),2.*Axis.Size2D()+1.6,2.,2);
                }
                if(const auto* Towers=Kit.Models.Find(FName(TEXT("ValeTurret"))))
                    for(const auto& Tower:*Towers)
                        Reserve(Tower.GetLocation()*.01,X,3.72*Tower.GetScale3D().X+1.6,3.72*Tower.GetScale3D().Y+1.6,2);
            }
            bool OffRoad(V P,double Margin) const
            {
                return FMath::Max(FMath::Abs(P.X),FMath::Abs(P.Y))<Survey::Edge &&
                    !Occupied[Cell(P.X)*Side+Cell(P.Y)] &&
                    Survey::RoadDistance(P.X,P.Y)>Margin;
            }
            bool Clear(V P,double Margin) const
            {
                return OffRoad(P,Margin) &&
                    Survey::RiverDistance(P.X,P.Y)>6.+Margin &&
                    !Survey::InCastle(P.X,P.Y,4.+Margin) && !Survey::Court(P.X,P.Y) &&
                    !(FMath::Abs(P.X-146.)<29. && FMath::Abs(P.Y-258.)<22.) &&
                    !(FMath::Abs(P.X+328.)<14. && Survey::RiverDistance(P.X,P.Y)<21.);
            }
        };

        struct Woodland
        {
            FWorkshop& Kit;
            GardenMask Site;
            const TArray<Survey::FTownPlot>& Buildings;
            Flora Canopy{1620},Bracken{5021},Minerals{808},Crofts{4211},Fallow{7661},Winds{10862};
            Flora Turf{58132},Storm{25004};
            Batch Obstacles,FieldWalls,Thorns,Branches;
            Batch Litter[100],Sprays[100],LowBrush[100];
            TArray<V> Trunks[100];
            TArray<FTransform> Bent,FrondFans,Heather,Duff,Roots,Sward;
            int Trees=0,Ferns=0,Rocks=0,Tufts=0;

            Woodland(FWorkshop& InKit,const TArray<Survey::FTownPlot>& Plots)
                :Kit(InKit),Site(Plots,InKit),Buildings(Plots) {}

            static int Patch(V P)
            {
                const int I=FMath::Clamp(FMath::FloorToInt((P.X+Survey::Edge)*.01),0,9);
                const int J=FMath::Clamp(FMath::FloorToInt((P.Y+Survey::Edge)*.01),0,9);
                return I*10+J;
            }

            void Boulder(V P,double Size)
            {
                // The six scans measure two metres across at unit scale, but have
                // quite different heights. Fit the collision to each scan.
                static const FName Stones[]={TEXT("MossRockA"),TEXT("MossRockB"),TEXT("MossRockC"),
                                             TEXT("MossRockD"),TEXT("MossRockE"),TEXT("MossRockF")};
                static constexpr double Heights[]={.874,.773,1.043,1.662,.804,.915};
                if(!Site.Clear(P,1.12*Size+.43)) return;
                const int Id=Minerals.Rng.RandRange(0,5);
                const double Scale=Size*Minerals.Range(.71,1.21);
                const double H=Scale*Heights[Id];
                V N;
                P.Z=FloorAt(P.X,P.Y,&N)-.31*H;
                if(N.Z<.64) return;
                const V Axis=(N+Z*.18).GetSafeNormal();
                const auto Face=FRotationMatrix::MakeFromZX(Axis,Radial(Circle*Minerals.Unit()));
                const V Dimensions(Size,Size*Minerals.Range(.82,1.1),Scale);
                if(!Seat(P,Face,.68*Dimensions.X,.76*Dimensions.Y,.27*H)) return;
                Kit.Slope(Stones[Id],P,Face.Rotator(),Dimensions);
                Rocks++;
                if(H<.36 || Size<.32) return;
                const V Rim=P+Axis*(H*.62);
                Obstacles.Rod(P-Axis*.35,Rim,Size*.75,Size*.56,FColor::White,FieldStone,8);
                Obstacles.Rod(Rim,P+Axis*H*.9,Size*.56,0.,FColor::White,FieldStone,8);
            }

            void Fronds(V P,double Size)
            {
                static const FName Sprouts[]={TEXT("FernA"),TEXT("FernB"),TEXT("FernC"),TEXT("FernD")};
                if(!Site.Clear(P,Size*.28)) return;
                V Normal;
                P.Z=FloorAt(P.X,P.Y,&Normal)-.04*Size;
                if(Normal.Z<.51) return;
                const auto Orientation=FRotationMatrix::MakeFromZX(Normal+Z*.09,Radial(Bracken.Unit()*Circle));
                const double Height=Size*Bracken.Range(.83,1.3);
                const FName Plant=Sprouts[Bracken.Rng.RandRange(0,3)];
                if(!Seat(P,Orientation,.36*Size,.36*Size,.08*Size)) return;
                // Broad crowns in established clumps, younger pinnae at the edges.
                if(Size>1.1 && Winds.Unit()<.36)
                    FrondFans.Emplace(Orientation.ToQuat(),P*100.,V(Size*.63,Size*.63,Height*.61));
                else Kit.Models.FindOrAdd(Plant).Emplace(Orientation.ToQuat(),P*100.,V(Size,Size,Height));
                ++Ferns;
            }

            void Reed(V P,double Size,double Heath)
            {
                if(!Site.Clear(P,.12)) return;
                V Normal;
                P.Z=FloorAt(P.X,P.Y,&Normal);
                if(Normal.Z<.54) return;
                // The larger model carries the distant tuft too. Avoid building
                // a second set of overlapping blades under every instance.
                if(Bracken.Unit()<.41)
                {
                    const auto Orientation=FRotationMatrix::MakeFromZX(Normal,Radial(Bracken.Unit()*Circle));
                    const double Height=Size*Bracken.Range(5.8,9.);
                    const bool Ling=Heath>.31 && Winds.Unit()<.41;
                    if(Ling)
                        Heather.Emplace(Orientation.ToQuat(),(P-Z*.008)*100.,V(.48+Size,.48+Size,Height*.293));
                    else if(Turf.Unit()<.81)
                    {
                        // Short turf spreads between the heather stools. On the
                        // road shoulder reduce its spread to keep both ruts bare.
                        const double R=FMath::Min(.52+Size,Survey::RoadDistance(P.X,P.Y)*.78);
                        if(R<.19 || !Seat(P,Orientation,1.11*R,.58*R,.042)) return;
                        Sward.Emplace(Orientation.ToQuat(),P*100.,V(R,R,Size*3.24));
                    }
                    else
                    {
                        // Keep the small white flowers in isolated clumps.
                        static const FName Tuft(TEXT("WyndTuft"));
                        Kit.Models.FindOrAdd(Tuft).Emplace(Orientation.ToQuat(),(P-Z*.008)*100.,
                                                         V(1.1+Size,1.1+Size,Height*.73));
                    }
                    Tufts++;
                }
                else Bracken.Grass(Litter[Patch(P)],P,Normal,Size,Heath);
            }

            void GroundCover(V P,bool NearTrack)
            {
                const double Size=Bracken.Range(.69,1.44);
                const V Axis=Radial(Bracken.Unit()*Circle);
                const int Count=Bracken.Rng.RandRange(2,NearTrack?6:4);
                for(int J=0;J<Count;J++)
                {
                    V Toe=P+Axis*(J*.31)+(Z^Axis)*Bracken.Range(-.5,.5);
                    Fronds(Toe,Size*Bracken.Range(.53,1.32));
                }
                for(int J=0;J<(NearTrack?8:2);J++)
                {
                    V Toe=P+Radial(Bracken.Unit()*Circle)*Bracken.Range(.13,2.18);
                    Reed(Toe,Size*Bracken.Range(.13,.32),.08);
                }
                if(NearTrack)
                {
                    // Fallen twigs and dry leaves lie on the actual ground triangle.
                    for(int J=0;J<3;++J)
                    {
                        V Toe=P+Radial(Bracken.Unit()*Circle)*Bracken.Range(.15,1.54);
                        if(!Site.Clear(Toe,.19)) continue;
                        V Up;
                        Toe.Z=FloorAt(Toe.X,Toe.Y,&Up)-.006;
                        if(Up.Z<.81) continue;
                        const auto Face=FRotationMatrix::MakeFromZX(Up,Radial(Circle*Bracken.Unit()));
                        const double Width=Bracken.Range(.72,1.24);
                        if(Seat(Toe,Face,.28*Width,.12*Width,.013))
                            Kit.Slope(TEXT("WyndLeaves"),Toe,Face.Rotator(),V(Width));
                    }
                }
                if(NearTrack && Bracken.Unit()<.42 && Site.Clear(P,.75))
                {
                    P.Z=FloorAt(P.X,P.Y)-.1;
                    Bracken.Bush(LowBrush[Patch(P)],P,.7,.65,Size*.65,18);
                }
            }

            void Grove(bool Distant)
            {
                static const FName Conifers[]={TEXT("PineA"),TEXT("PineB"),TEXT("PineC"),TEXT("PineD")};
                // Sample the canopy on a jittered lattice. Preserve the dense
                // stands beside woodland paths when thinning the outer hills.
                TArray<V> GroveSites,Verge;
                const int Half=Distant?86:97;
                const double Pitch=(Distant?1050.:Survey::Edge)/Half;
                for(int I=-Half;I<Half;I++)
                for(int J=-Half;J<Half;J++)
                {
                    const double A=(I+Canopy.Range(.08,.92))*Pitch;
                    const double B=(J+Canopy.Range(.08,.92))*Pitch;
                    const V P(A,B,0.);
                    const double Radius=FMath::Max(FMath::Abs(A),FMath::Abs(B));
                    if(Distant!=(Radius>=Survey::Edge)) continue;
                    if(Distant)
                    {
                        if(P.Size2D()>1050. || Survey::RiverDistance(A,B)<12.) continue;
                        const double Weight=Fade(.17,.77,Survey::Canopy(P)+.38*Noise(A,B,132.));
                        if(Canopy.Unit()>Weight*Fade(1050.,710.,Radius)) continue;
                    }
                    else
                    {
                        if(!Site.Clear(P,1.48)) continue;
                        const double Density=Survey::Canopy(P);
                        const double Chance=.974*Fade(.15,.74,Density);
                        if(Canopy.Unit()>Chance) continue;
                        if(Survey::RoadDistance(A,B)<13.) { Verge.Add(P); continue; }
                    }
                    GroveSites.Add(P);
                }
                const int Capacity=Distant?15100:7900;
                int Slots=FMath::Max(0,Capacity-Trees-Verge.Num());
                while(GroveSites.Num()>Slots)
                    GroveSites.RemoveAtSwap(Canopy.Rng.RandRange(0,GroveSites.Num()-1),1,EAllowShrinking::No);
                GroveSites.Append(Verge);
                for(V P:GroveSites)
                {
                    V Up;
                    P.Z=FloorAt(P.X,P.Y,&Up);
                    // Shallow rooted windbreaks on high ridges give way to tighter
                    // stands of vigorous, older pines in the shelter of the glens.
                    if(Up.Z<.69) continue;
                    const double Shelter=Fade(.63,.98,Up.Z)*Fade(.08,.62,Survey::Canopy(P));
                    const double Tall=Canopy.Range(.54,1.09)+.29*Shelter+.19*Noise(P.X,P.Y,46.);
                    const double Spread=Tall*Canopy.Range(.88,1.24)+(Distant?.34:0.);
                    V Base=P;
                    P.Z-=.21*Tall+.32*(1.-Up.Z);
                    Kit.Add(Conifers[Canopy.Rng.RandRange(0,3)],P,Canopy.Range(0.,360.),V(Spread,Spread,Tall));
                    ++Trees;
                    if(Distant) continue;
                    Obstacles.Rod(P-Z*.47,P+Z*(5.6*Tall),.23*Spread,.15*Spread,Bark,TreeBark,8);
                    const V Side=Radial(Bracken.Unit()*Circle);
                    const bool NearTrack=Survey::RoadDistance(P.X,P.Y)<12.;
                    if(NearTrack && Up.Z>.89)
                    {
                        const auto Frame=FRotationMatrix::MakeFromZX(Up,Side);
                        const double R=FMath::Clamp(Spread,.72,1.26);
                        Base.Z-=.023;
                        if(Seat(Base,Frame,.69*R,.69*R,.112))
                            Roots.Emplace(Frame.ToQuat(),Base*100.,V(R,R,Tall));
                    }
                    if(NearTrack || Bracken.Unit()<.50)
                        GroundCover(P+Side*Bracken.Range(.58,3.),NearTrack);
                    if(Fallow.Unit()<(NearTrack?.38:.11))
                    {
                        const V Edge=P-Side*Fallow.Range(1.4,3.9);
                        YoungFir(Edge,Fallow.Range(.12,.39));
                        if(NearTrack) Thicket(Edge,Z^Side,Fallow.Range(.4,.83));
                    }
                    if(Minerals.Unit()<.13)
                        Boulder(P-Side*Minerals.Range(1.1,3.2),Minerals.Range(.23,1.42));
                }
            }

            // Unbuilt lots behind the tenements transition through pockets of
            // bramble and young pine to the open forest. Keep the bridge deck,
            // the two long landmark views and the high cliff walk entirely clear.
            static bool OpenView(V P)
            {
                return (P.X>-229. && P.X<206. && FMath::Abs(P.Y-12.)<57.) ||
                       (P.X>-65. && P.X<235. && FMath::Abs(P.Y+186.-.077*P.X)<18.) ||
                       (P.X>90. && P.X<250. && P.Y>42. && P.Y<207.) ||
                       (P.X>112. && P.X<308. && FMath::Abs(P.Y+115.)<13.);
            }

            void YoungFir(V P,double H)
            {
                if(!Site.Clear(P,FMath::Max(1.2,3.2*H)) || OpenView(P)) return;
                V Up;
                P.Z=FloorAt(P.X,P.Y,&Up)-.22*H;
                if(Up.Z<.79) return;
                const double Spread=H*Fallow.Range(.99,1.28);
                Kit.Add(Fallow.Unit()<.56?TEXT("PineC"):TEXT("PineD"),P,Fallow.Range(0.,360.),
                        V(Spread,Spread,H));
                if(H>.43) Obstacles.Rod(P-Z*.22,P+Z*(5.6*H),.21*Spread,.14*Spread,Bark,TreeBark,7);
                ++Trees;
            }

            // Ground a coppice on the lee of a rock or along a strip of damp earth.
            // Each lateral shoot tapers away from the parent. Taller trees remain
            // sparse enough to see the rooftops through their branches.
            void Thicket(V P,V Along,double Size)
            {
                const int Count=Fallow.Rng.RandRange(3,6);
                for(int J=0;J<Count;++J)
                {
                    const double T=J/double(Count);
                    const V Root=P+Size*(Along*(T*3.4)+(Z^Along)*Fallow.Range(-.58,.58));
                    const double Radius=Size*(1.-.56*T)*Fallow.Range(.71,1.15);
                    if(!Site.Clear(Root,Radius+.25)) continue;
                    V Up;
                    V Base=Root;
                    Base.Z=FloorAt(Root.X,Root.Y,&Up);
                    if(Up.Z<.65) continue;
                    Fallow.Bush(Sprays[Patch(Base)],Base,Radius,Radius*.84,Radius*Fallow.Range(.78,1.53),
                                J?16:24);
                    V Toe=Base+(Z^Along)*(Radius*Fallow.Range(.6,1.5));
                    Fronds(Toe,Radius*Fallow.Range(.52,.94));
                    Reed(Toe+Along*.36,Radius*.38,.22);
                }
            }

            void Gardens(AActor* Owner,UMaterialInterface* Surface)
            {
                int Coppice=0;
                // Stratify across the whole burgh so each lot is sampled.
                for(int I=-25;I<27;++I)
                for(int J=-29;J<29;++J)
                {
                    V P((I+Fallow.Unit())*10.,(J+Fallow.Unit())*10.,0.);
                    if(!Site.Clear(P,1.2)) continue;
                    V Up;
                    P.Z=FloorAt(P.X,P.Y,&Up);
                    if(Up.Z<.60) continue;
                    const double Growth=Noise(P.X,P.Y,31.)+.4*Noise(P.X,P.Y,11.);
                    const V Across=Up.Z<.97?(Z^Up).GetSafeNormal():Radial(Circle*Fallow.Unit());
                    if(Growth>-.12 || Up.Z<.88)
                        Thicket(P,Across,Fallow.Range(.52,1.36));
                    if(Up.Z<.9 && Fallow.Unit()<.51)
                    {
                        Boulder(P,Fallow.Range(.74,1.48));
                        Boulder(P+Across*1.32,Fallow.Range(.33,.69));
                    }
                    if(Growth<.08 || OpenView(P) || Up.Z<.83 || !Site.Clear(P,3.9)) continue;
                    if(Coppice<32 && Fallow.Unit()<.17)
                    {
                        Fallow.CrownLeaves=&Sprays[Patch(P)];
                        Fallow.Oak(Thorns,Branches,P.X,P.Y,Fallow.Range(7.4,13.8),false);
                        Fallow.CrownLeaves=nullptr;
                        Branches.Submit(Owner,Surface,false,true,false,false,43100.f);
                        ++Coppice;
                    }
                    else if(Growth>.21)
                    {
                        YoungFir(P,Fallow.Range(.55,1.15));
                        YoungFir(P+Across*Fallow.Range(2.9,4.7),Fallow.Range(.26,.65));
                    }
                }
            }

            // Follow the fall line with progressively smaller fragments below the
            // parent outcrop. Colonise sheltered crevices with low spreading ferns.
            void Scree()
            {
                for(int K=0;K<1400;++K)
                {
                    V P(Fallow.Range(-477.,478.),Fallow.Range(-479.,479.),0.);
                    if(!Site.Clear(P,3.) ||
                        Survey::RiverDistance(P.X,P.Y)<40. || OpenView(P)) continue;
                    V Up;
                    P.Z=FloorAt(P.X,P.Y,&Up);
                    if(Up.Z<.67 || Up.Z>.965) continue;
                    const V Down=Up.GetSafeNormal2D(),Along=Z^Down;
                    const double Size=Fallow.Range(.96,2.23);
                    Boulder(P,Size);
                    for(int J=1;J<=3;++J)
                    {
                        const V Q=P+Size*(Down*(J*.83)+Along*Fallow.Range(-1.4,1.4));
                        Boulder(Q,Size*Fallow.Range(.62,1.04)/(1.+J*.68));
                        Fronds(Q+Along*.59,Fallow.Range(.47,1.38));
                    }
                    Thicket(P-Along*Size,-Along,Fallow.Range(.47,1.36));
                }
            }

            // Dwarf gorse and windswept grass appear in long drifts around the
            // moor. Instanced flower heads provide the close detail. The wider
            // shoots carry the outline beyond the small tuft's cull distance.
            void Drift(V P,V Along,double Height)
            {
                const int Tint=Fallow.Rng.RandRange(154,226);
                const V Across=Z^Along;
                const int Count=Fallow.Rng.RandRange(5,12);
                for(int J=0;J<Count;++J)
                {
                    const double T=2.*J/Count-1.;
                    const double Spread=1.-.64*T*T;
                    V Root=P+(Along*(T*3.7)+Across*(Spread*Fallow.Range(-1.11,1.11)))*Height;
                    if(!Site.Clear(Root,.39)) continue;
                    V N;
                    Root.Z=FloorAt(Root.X,Root.Y,&N)-.035;
                    if(N.Z<.78) continue;
                    const double H=Height*Spread*Fallow.Range(.74,1.13);
                    Batch& Growth=LowBrush[Patch(Root)];
                    for(int I=0;I<4;++I)
                    {
                        const V Face=Radial(1.571*I+Fallow.Range(-.41,.41));
                        const V Dir=Face*Fallow.Range(.43,.89)+Z*Fallow.Range(.71,1.12)+Along*.25;
                        Fallow.Spray(Growth,Root,Dir*H,H*Fallow.Range(.78,1.06),FColor(Tint+13,Tint,Tint-61));
                    }
                    if(J%3==0)
                        Reed(Root+Across*.19,H*.86,.81);
                }
            }

            void Moor()
            {
                // Heather and scree collect in ribbons across the braes, with
                // fresh growth near the edge of the two woodland tracks.
                for(int K=0;K<135;K++)
                {
                    const V Centre(Minerals.Range(-430.,486.),Minerals.Range(-486.,486.),0.);
                    if(Survey::Canopy(Centre)<.21) continue;
                    const V Along=Radial(Minerals.Range(-.55,.42));
                    for(int J=0;J<8;J++)
                        Boulder(Centre+Along*Minerals.Range(-8.,8.)+(Z^Along)*Minerals.Range(-2.,2.),
                                Minerals.Range(.31,2.31));
                }
                for(int K=0;K<180;K++)
                {
                    const V P=V(289.,160.,0.)+Radial(Bracken.Unit()*Circle)*Bracken.Range(2.,42.);
                    GroundCover(P,true);
                    if(K%5==0) Boulder(P,Minerals.Range(.33,1.19));
                }
                for(int K=0;K<22200;K++)
                {
                    V P(Bracken.Range(-497.,490.),Bracken.Range(-493.,494.),0.);
                    if(!Site.Clear(P,.32)) continue;
                    const double Density=Survey::Canopy(P),Distance=Survey::RoadDistance(P.X,P.Y);
                    if(Density>.42)
                    {
                        if(Distance<6. && Bracken.Unit()<.57) GroundCover(P,true);
                        continue;
                    }
                    const double Growth=Noise(P.X,P.Y,24.)+.36*Noise(P.X,P.Y,7.);
                    if(Growth<-.17 && Distance>5.) continue;
                    const double Heath=FMath::Clamp(.21+Growth-.36*Density,0.,1.);
                    for(int J=0;J<4;J++)
                        Reed(P+Radial(Bracken.Unit()*Circle)*Bracken.Range(0.,1.52),
                            Bracken.Range(.16,.41)*(1.+.49*Growth),Heath);
                    if(Growth>.01 && Fallow.Unit()<.44)
                        Drift(P,Radial(.31+Noise(P.X,P.Y,66.)*.8),Fallow.Range(.28,.68));
                    if(Growth>.22 && Bracken.Unit()<.18 && Distance>1.4)
                    {
                        P.Z=FloorAt(P.X,P.Y)-.16;
                        Bracken.Bush(Sprays[Patch(P)],P,.89,.86,Bracken.Range(.53,1.15),21);
                    }
                }
            }

            // The eye resolves individual grass stems at the verge, with
            // patches of heather and bracken between the field boundaries.
            void Verges()
            {
                for(const Survey::FStreet& S:Survey::Streets())
                {
                    const V D=S.B-S.A,Across=(Z^D).GetSafeNormal();
                    const double Length=D.Size2D();
                    const bool Rural=S.Type==Survey::Cart || S.Type==Survey::Trail || S.Type==Survey::Ledge;
                    const double Interval=Rural?1.:3.8;
                    for(double T=0.;T<Length;T+=Interval*Bracken.Range(.46,1.48))
                    {
                        const double Side=Bracken.Unit()>.5?1.:-1.;
                        const V P=S.A+D*(T/Length)+Across*(Side*(S.Half+Bracken.Range(.25,3.7)));
                        if(!Site.Clear(P,.2))continue;
                        const double Heath=.35+.59*Noise(P.X,P.Y,12.);
                        const double H=Bracken.Range(.24,.52)*(Rural?1.:.53);
                        for(int J=0;J<6;++J)
                            Reed(P+Radial(Circle*Bracken.Unit())*Bracken.Range(.0,1.39),
                                H*Bracken.Range(.53,1.2),Heath);
                        if(Rural && Fallow.Unit()<.72)
                            Drift(P+Across*Side*Fallow.Range(.13,3.4),D.GetSafeNormal2D(),Fallow.Range(.23,.54));
                        if(Rural && Bracken.Unit()<.24)
                        {
                            if(Heath>.26)
                                Fronds(P,Bracken.Range(.37,1.34));
                            else if(Site.Clear(P,.63))
                                Bracken.Bush(LowBrush[Patch(P)],V(P.X,P.Y,FloorAt(P.X,P.Y)-.08),
                                    .69,.54,Bracken.Range(.32,.76),15);
                        }
                    }
                }
                // The trees around the priory are old, narrow and wind-shaped.
                // Keep the cemetery gate, stair and bridge approaches clear.
                for(int I=0;I<122;++I)
                {
                    V P(Bracken.Range(55.,215.),Bracken.Range(87.,253.),0.);
                    if(!Site.Clear(P,2.8) || P.X<89. || (P.X<170. && P.Y<237.) ||
                        P.X>206. || P.Y<167.) continue;
                    V Up;
                    P.Z=FloorAt(P.X,P.Y,&Up)-.22;
                    if(Up.Z<.83)continue;
                    const double Size=Bracken.Range(.74,1.46);
                    Kit.Add(I%2?TEXT("PineB"):TEXT("PineD"),P,Bracken.Range(-180.,180.),V(.48+.32*Size,.48+.32*Size,Size));
                    Obstacles.Rod(P-Z*.5,P+Z*5.,.19,.12,Bark,TreeBark,8);
                    GroundCover(P+X*.87,true);
                    ++Trees;
                }
                for(int I=0;I<3950;++I)
                {
                    V P(Bracken.Range(-488.,-248.),Bracken.Range(-422.,399.),0.);
                    if(!Site.Clear(P,.85) || Noise(P.X,P.Y,30.)<-.14)continue;
                    if(Bracken.Unit()<.33)
                    {
                        P.Z=FloorAt(P.X,P.Y)-.08;
                        Bracken.Bush(Sprays[Patch(P)],P,1.05,.94,Bracken.Range(.47,1.21),24);
                    }
                    for(int J=0;J<12;++J)
                        Reed(P+Radial(Circle*Bracken.Unit())*Bracken.Range(.3,2.8),Bracken.Range(.21,.61),.57);
                }
            }

            // A single shared mesh carries a whole strip of wind-bent stems.
            // Limit the width along steep shelves and bury the outer roots.
            void Stand(V P,V Along,double Size,bool Shade)
            {
                if(!Site.Clear(P,.18)) return;
                V N;
                P.Z=FloorAt(P.X,P.Y,&N)-.014;
                if(N.Z<.71) return;
                const auto Frame=FRotationMatrix::MakeFromZX(N,Along);
                const bool Frond=Shade && Winds.Unit()<.51;
                const double Width=Size*Winds.Range(.81,1.18);
                const double H=Size*Winds.Range(.59,.96);
                if(!Frond && !Seat(P,Frame,.67*Width,.23*Size,.077*H)) return;
                (Frond?FrondFans:Bent).Emplace(Frame.ToQuat(),P*100.,V(Width,Size,H));
            }

            // Low, wind-flattened grass carries the contour between the larger
            // clumps. Leave cropped breaks on exposed shoulders and wet rock.
            void Pasture()
            {
                for(int I=-62;I<62;++I)
                for(int J=-62;J<62;++J)
                {
                    V P((I+Turf.Unit())*8.,(J+Turf.Unit())*8.,0.);
                    if(!Site.Clear(P,1.45) || Survey::Canopy(P)>.53) continue;
                    V Up;
                    P.Z=FloorAt(P.X,P.Y,&Up);
                    if(Up.Z<.68) continue;
                    const double Cover=Noise(P.X,P.Y,27.)+.56*Noise(P.X,P.Y,8.)-.24*Up.X;
                    if(Cover<-.19) continue;
                    const V Along=Up.Z<.976?(Z^Up).GetSafeNormal():Radial(.34+Noise(P.X,P.Y,46.));
                    const V Across=Z^Along;
                    const double Height=Turf.Range(.52,1.16)*(.98+.6*Cover);
                    const int Count=Turf.Rng.RandRange(4,9);
                    for(int K=0;K<Count;++K)
                    {
                        const double T=2.*K/(Count-1)-1.;
                        V Q=P+Along*(4.6*T)+Across*Turf.Range(-1.62,1.62);
                        const double R=Turf.Range(.84,1.61)*(1.-.47*T*T);
                        if(!Site.Clear(Q,1.25*R)) continue;
                        V Normal;
                        Q.Z=FloorAt(Q.X,Q.Y,&Normal);
                        if(Normal.Z<.69) continue;
                        const auto Frame=FRotationMatrix::MakeFromZX(Normal,Along+Across*Turf.Range(-.62,.62));
                        const double H=Height*Turf.Range(.81,1.26);
                        if(Seat(Q,Frame,1.11*R,.55*R,.048*H))
                            Sward.Emplace(Frame.ToQuat(),Q*100.,V(R,.96*R,H));
                    }
                }
            }

            // Floodplain scrub follows the changing high-water mark above
            // the rushes. Taper the woody growth through wet sedge into the
            // meadow and leave the wading line and its two landings clear.
            void Floodplain()
            {
                Flora Bank(9104);
                int Shrubs=0;
                for(double Hand:{-1.,1.})
                for(double N=-494.;N< -231.;N+=Bank.Range(1.2,3.7))
                {
                    const double Cluster=Noise(N,Hand*67.,19.)+.54*Noise(Hand*33.,N,6.);
                    if(Cluster<-.13) continue;
                    const double Width=Bank.Range(3.7,11.6);
                    const double Size=Bank.Range(.71,1.29);
                    const int Count=Bank.Rng.RandRange(5,12);
                    for(int I=0;I<Count;++I)
                    {
                        const double T=2.*I/(Count-1)-1.;
                        const double A=N+T*4.8;
                        if(FMath::Abs(A-Survey::FordNorth)<4.8) continue;
                        const double Gap=Width+Bank.Range(-2.6,3.9);
                        V P(A,Survey::Channel(A)+Hand*(Survey::Radius(A)+Gap),0.);
                        if(!Site.OffRoad(P,1.32)) continue;
                        V Up;
                        P.Z=FloorAt(P.X,P.Y,&Up);
                        const double Rise=P.Z-Survey::Water(A);
                        if(Up.Z<.81 || Rise<.19 || Rise>2.2) continue;
                        const double R=Size*(1.-.43*T*T)*Bank.Range(.72,1.21);
                        const V Tangent(1.,.5*(Survey::Channel(A+1.)-Survey::Channel(A-1.)),0.);
                        const auto Frame=FRotationMatrix::MakeFromZX(Up,Tangent+Y*Bank.Range(-.64,.64));
                        if(Rise<.45 || Rise>1.54 || I%3==0)
                        {
                            if(Seat(P,Frame,.64*R,.23*R,.069*R))
                                Bent.Emplace(Frame.ToQuat(),P*100.,V(R,R,R*.81));
                        }
                        else
                        {
                            const auto Shrub=FRotationMatrix::MakeFromZX(Up,Radial(Circle*Bank.Unit()));
                            Kit.Slope(TEXT("ValeBogMyrtle"),P-Z*.036,Shrub.Rotator(),
                                      V(R,R,R*Bank.Range(.67,1.1)));
                            ++Shrubs;
                        }
                    }
                }
                UE_LOG(LogTemp,Display,TEXT("VALE_FLOODPLAIN %d sweet gale shrubs"),Shrubs);
            }

            // The four-metre reserve keeps trees and thickets back from the
            // tenements. Inside it, check each short grass mat against actual
            // footprints, including neighbouring doorsteps and raised walks.
            bool Yard(V P,double R) const
            {
                if(Site.Occupied[GardenMask::Cell(P.X)*GardenMask::Side+GardenMask::Cell(P.Y)]!=1 ||
                   Survey::RoadDistance(P.X,P.Y)<R+.18 || Survey::RiverDistance(P.X,P.Y)<4.+R ||
                   Survey::Court(P.X,P.Y) || Survey::InCastle(P.X,P.Y,4.) || Survey::OnBridge(P.X,P.Y))
                    return false;
                for(const auto& Plot:Buildings)
                {
                    const V D=P-Plot.Origin;
                    if(D.SizeSquared2D()>1296.) continue;
                    const double U=D|Plot.Face;
                    if(U> -Plot.HalfDepth-R && U<Plot.HalfDepth+1.34+R &&
                       FMath::Abs(D|(Z^Plot.Face))<Plot.HalfWidth+R) return false;
                }
                return true;
            }

            void Backyards()
            {
                Flora Garden(74013);
                int Patches=0;
                for(const auto& Plot:Buildings)
                {
                    if(Plot.HalfDepth>5.3) continue;
                    const V Right=Z^Plot.Face;
                    for(V Out:{Right,-Right,-Plot.Face})
                    {
                        const bool Rear=(Out|Plot.Face)<-.9;
                        const double Reach=Rear?Plot.HalfWidth:Plot.HalfDepth;
                        const V Wall=Plot.Origin+Out*(Rear?Plot.HalfDepth:Plot.HalfWidth);
                        const V Along=Z^Out;
                        for(double T=Garden.Range(-Reach,-Reach+2.);T<Reach;T+=Garden.Range(2.,4.7))
                        {
                            const V Seed=Wall+Along*T;
                            const double Cover=Noise(Seed.X,Seed.Y,8.)+.36*Garden.Unit();
                            if(Cover<-.19) continue;
                            const double Spread=Garden.Range(1.31,3.62);
                            for(int K=0;K<7;++K)
                            {
                                const bool Wash=K<2;
                                const double Gap=Wash?Garden.Range(.45,.92):Garden.Range(.91,Spread);
                                V P=Seed+Along*Garden.Range(-1.48,1.48)+Out*Gap;
                                const double R=Wash?.42:Garden.Range(.49,.87);
                                if(!Yard(P,R)) continue;
                                V Up;
                                P.Z=FloorAt(P.X,P.Y,&Up);
                                if(Up.Z<.79 || FMath::Abs(P.Z-Wall.Z)>5.) continue;
                                const auto Frame=FRotationMatrix::MakeFromZX(Up,Along+Out*Garden.Range(-.52,.52));
                                if(Wash)
                                {
                                    if(!Seat(P,Frame,.36,.27,.014)) continue;
                                    if(K==0) Kit.Slope(TEXT("ValeGravel"),P-Z*.005,Frame.Rotator(),V(.59,.31,.68));
                                    else Duff.Emplace(Frame.ToQuat(),P*100.,V(.59,.87,.83));
                                }
                                else
                                {
                                    const double Height=Garden.Range(.48,.89)*(.91+.52*Cover);
                                    if(!Seat(P,Frame,1.09*R,.48*R,.048*Height)) continue;
                                    if(K==2 && Cover>.26)
                                        Bent.Emplace(Frame.ToQuat(),P*100.,V(R,R,Height*.72));
                                    else Sward.Emplace(Frame.ToQuat(),P*100.,V(.88*R,.86*R,Height));
                                }
                                ++Patches;
                            }
                        }
                    }
                }
                UE_LOG(LogTemp,Display,TEXT("VALE_YARDS %d patches below tenements"),Patches);
            }

            // Check only the cells a stem or fallen bough can reach. This
            // includes the young trees and distant pines just over the rim.
            bool NearTrunk(V P,double RadiusSquared) const
            {
                const int Cell=Patch(P);
                for(int I=FMath::Max(0,Cell/10-1);I<=FMath::Min(9,Cell/10+1);++I)
                for(int J=FMath::Max(0,Cell%10-1);J<=FMath::Min(9,Cell%10+1);++J)
                for(const V& Tree:Trunks[I*10+J])
                    if(V::DistSquared2D(Tree,P)<RadiusSquared) return true;
                return false;
            }

            // Storm damage along exposed stretches of forest path. Keep the
            // broken trunk, shadow and narrow blocker on the same tilted axis.
            void Windfall()
            {
                for(const TCHAR* Name:{TEXT("PineA"),TEXT("PineB"),TEXT("PineC"),TEXT("PineD")})
                if(const auto* TreesOfKind=Kit.Models.Find(FName(Name)))
                for(const FTransform& Tree:*TreesOfKind)
                {
                    const V P=Tree.GetLocation()*.01;
                    Trunks[Patch(P)].Add(P);
                }
                int Count=0;
                for(const auto& S:Survey::Streets())
                {
                    if(S.Type!=Survey::Trail && S.Type!=Survey::Cart &&
                       !(S.Type==Survey::Ledge && S.A.Y>126.)) continue;
                    const V Along=(S.B-S.A).GetSafeNormal2D(),Side=Z^Along;
                    const double Length=V::Dist2D(S.A,S.B);
                    for(double T=Storm.Range(2.,11.);T<Length;T+=Storm.Range(8.,22.))
                    {
                        const V Out=Storm.Unit()<.5?-Side:Side;
                        V P=S.A+Along*T+Out*(S.Half+Storm.Range(1.69,5.21));
                        if(!Site.Clear(P,1.52) || OpenView(P) || Survey::Canopy(P)<.38) continue;
                        V Up;
                        P.Z=FloorAt(P.X,P.Y,&Up)-.063;
                        if(Up.Z<.91) continue;
                        // A snapped stem needs a gap in the surviving stand.
                        if(NearTrunk(P,1.6)) continue;
                        const V Wind=Radial(Storm.Range(-.51,1.2));
                        const auto Frame=FRotationMatrix::MakeFromZX(Up,Wind);
                        const double R=Storm.Range(.63,1.21),Height=Storm.Range(.34,1.34);
                        if(!Seat(P,Frame,.51*R,.51*R,.081)) continue;
                        Kit.Slope(TEXT("ValeSnag"),P,Frame.Rotator(),V(R,R,Height));
                        const V Head=P+Frame.GetUnitAxis(EAxis::X)*(.168*R)+Up*(1.46*Height);
                        Obstacles.Rod(P-Up*.31,Head,.35*R,.17*R,Bark,TreeBark,8);
                        ++Count;
                        for(int J=0;J<5;++J)
                        {
                            V Q=P+Wind*Storm.Range(.34,2.34)+Along*Storm.Range(-1.03,1.03);
                            if(!Site.Clear(Q,.79)) continue;
                            V N;
                            Q.Z=FloorAt(Q.X,Q.Y,&N);
                            if(N.Z<.79) continue;
                            const auto Root=FRotationMatrix::MakeFromZX(N,Wind+Out*Storm.Range(-.53,.53));
                            const double Size=Storm.Range(.53,1.24);
                            if(J<2)
                                FrondFans.Emplace(Root.ToQuat(),(Q-Z*.033)*100.,V(Size));
                            else if(Seat(Q,Root,.53*Size,.28*Size,.012))
                                Duff.Emplace(Root.ToQuat(),Q*100.,V(Size));
                        }
                    }
                }
                UE_LOG(LogTemp,Display,TEXT("VALE_WINDFALL %d broken pines"),Count);
            }

            // A low, half-buried bole leaves a damp pocket for young fronds.
            // Test the splintered end as well as the middle before placing a
            // log across a crease in the ground or beside a bend in the path.
            void FallenPines()
            {
                Flora Decay(38971);
                int Logs=0;
                auto Settle=[&](V P,V Axis,double Scale)
                {
                    V Up;
                    P.Z=FloorAt(P.X,P.Y,&Up)-.018;
                    if(Up.Z<.87 || OpenView(P)) return;
                    const auto Frame=FRotationMatrix::MakeFromZX(Up,Axis);
                    const V Along=Frame.GetUnitAxis(EAxis::X),Side=Frame.GetUnitAxis(EAxis::Y);
                    if(!Seat(P,Frame,1.51*Scale,.31*Scale,.084*Scale)) return;
                    for(double T:{-1.88,-1.21,-.55,.0,.68,1.43})
                    {
                        const V Q=P+Along*(T*Scale);
                        if(!Site.Clear(Q,.74) || NearTrunk(Q,.68) ||
                           FMath::Abs(Q.Z-FloorAt(Q.X,Q.Y))>.155*Scale) return;
                    }
                    const double Width=Decay.Range(.76,1.14);
                    Kit.Slope(TEXT("ValeNurseLog"),P,Frame.Rotator(),V(Scale,Width,Width*.85));
                    ++Logs;
                    for(int J=0;J<7;++J)
                    {
                        V Q=P+Along*(Scale*Decay.Range(-1.68,.94))+Side*Decay.Range(-.95,-.24);
                        if(!Site.Clear(Q,.55)) continue;
                        V N;
                        Q.Z=FloorAt(Q.X,Q.Y,&N);
                        if(N.Z<.82) continue;
                        const auto Root=FRotationMatrix::MakeFromZX(N,Along+Side*Decay.Range(-.66,.66));
                        const double Size=Decay.Range(.42,.9);
                        if(J<2) FrondFans.Emplace(Root.ToQuat(),(Q-Z*.035)*100.,V(Size));
                        else if(Seat(Q,Root,.61*Size,.33*Size,.012))
                            Duff.Emplace(Root.ToQuat(),Q*100.,V(Size));
                    }
                };
                // Index stumps before adding any new key to the model map.
                if(const auto* Stumps=Kit.Models.Find(TEXT("ValeSnag")))
                for(const FTransform& Stump:*Stumps)
                {
                    const V Base=Stump.GetLocation()*.01;
                    Trunks[Patch(Base)].Add(Base);
                }
                for(const auto& Way:Survey::Streets())
                {
                    if(Way.Type!=Survey::Trail && Way.Type!=Survey::Cart &&
                       !(Way.Type==Survey::Ledge && Way.A.Y>126.)) continue;
                    const V Along=(Way.B-Way.A).GetSafeNormal2D(),Side=Z^Along;
                    const double Length=V::Dist2D(Way.A,Way.B);
                    for(double T=Decay.Range(3.,12.);T<Length;T+=Decay.Range(9.,21.))
                    {
                        const V Out=Decay.Unit()<.5?Side:-Side;
                        const V P=Way.A+Along*T+Out*(Way.Half+Decay.Range(1.22,3.9));
                        if(Survey::Canopy(P)<.39) continue;
                        const V Axis=Along*FMath::Sign(Decay.Unit()-.5)+Out*Decay.Range(-.5,.59);
                        Settle(P,Axis,Decay.Range(.68,1.28));
                    }
                }
                UE_LOG(LogTemp,Display,TEXT("VALE_DECAY %d fallen pines"),Logs);
            }

            void Underwood()
            {
                Pasture();
                Floodplain();
                Windfall();
                FallenPines();
                Backyards();
                // Break up the mown shoulder. A grazed inner strip follows the
                // wheel track, backed by taller fans in the hollows beyond it.
                for(const auto& S:Survey::Streets())
                {
                    if(S.Type!=Survey::Cart && S.Type!=Survey::Trail &&
                       !(S.Type==Survey::Ledge && S.A.Y>121.)) continue;
                    const V Along=(S.B-S.A).GetSafeNormal2D(),Side=Z^Along;
                    const double Length=(S.B-S.A).Size2D();
                    for(double Hand:{-1.,1.})
                    for(double T=Winds.Unit();T<Length;T+=Winds.Range(.73,1.44))
                    {
                        const V P=S.A+Along*T+Side*(Hand*S.Half);
                        const double Growth=Noise(P.X,P.Y,11.);
                        const bool Shade=Survey::Canopy(P)>.44;
                        const V Face=Along*Hand+Side*Winds.Range(-.56,.56);
                        if(Growth>-.33 || Winds.Unit()<.48)
                            Stand(P+Side*(Hand*Winds.Range(.21,.57)),Face,Winds.Range(.6,1.09),false);
                        if(Growth>-.16)
                        {
                            Stand(P+Side*(Hand*Winds.Range(.93,1.71)),-Face,Winds.Range(.95,1.56),Shade);
                            if(Winds.Unit()<.51)
                                Stand(P+Side*(Hand*Winds.Range(1.9,4.4)),Side,Winds.Range(.98,1.76),Shade);
                        }
                        if(!Shade || Winds.Unit()>.43) continue;
                        V Toe=P-Side*(Hand*Winds.Range(.14,1.12));
                        V N;
                        Toe.Z=FloorAt(Toe.X,Toe.Y,&N);
                        const auto Frame=FRotationMatrix::MakeFromZX(N,Face+Side*Growth*2.);
                        const double Size=1.26+.41*Growth;
                        if(N.Z>.86 && Seat(Toe,Frame,.51*Size,.37*Size,.013))
                            Duff.Emplace(Frame.ToQuat(),Toe*100.,V(Size));
                    }
                }
                // Contour strips. Dense woods have their own ground layer.
                // The ungrazed upper slopes carry more grass than the crofts.
                constexpr int Rows=61;
                constexpr double Pitch=Survey::Edge/Rows;
                for(int I=-Rows;I<Rows;++I)
                for(int J=-Rows;J<Rows;++J)
                {
                    V P((I+Winds.Unit())*Pitch,(J+Winds.Unit())*Pitch,0.);
                    if(OpenView(P) || !Site.Clear(P,2.)) continue;
                    V Up;
                    const double Height=FloorAt(P.X,P.Y,&Up);
                    if(Up.Z<.74) continue;
                    const bool Shade=Survey::Canopy(P)>.45;
                    const double Growth=Noise(P.X,P.Y,31.);
                    if(Growth<(Shade?.21:.09-.54*Fade(55.,115.,Height))) continue;
                    const V Along=Up.Z<.986?(Z^Up).GetSafeNormal():Radial(Winds.Range(-1.,1.35));
                    const V Across=Z^Along;
                    const int Count=Winds.Rng.RandRange(3,6);
                    for(int K=0;K<Count;++K)
                    {
                        const double T=K/double(Count-1)-.5;
                        const double Drift=Winds.Range(-1.18,1.18);
                        const V Root=P+Along*(T*6.1)+Across*Drift;
                        const V Lean=Along*(K%2?-1.:1.)+Across*Drift;
                        Stand(Root,Lean,Winds.Range(1.12,1.89)*(1.-1.9*T*T),Shade);
                    }
                }
                UE_LOG(LogTemp,Display,TEXT("VALE_UNDERWOOD %d bent grass stands, %d bracken fans, %d heather plants, %d litter patches, %d root systems, %d fescue mats"),
                       Bent.Num(),FrondFans.Num(),Heather.Num(),Duff.Num(),Roots.Num(),Sward.Num());
                Kit.Models.Add(TEXT("ValeSward"),MoveTemp(Sward));
                Kit.Models.Add(TEXT("ValeBent"),MoveTemp(Bent));
                Kit.Models.Add(TEXT("ValeBracken"),MoveTemp(FrondFans));
                Kit.Models.Add(TEXT("ValeHeather"),MoveTemp(Heather));
                Kit.Models.Add(TEXT("ValeDuff"),MoveTemp(Duff));
                Kit.Models.Add(TEXT("ValeRoots"),MoveTemp(Roots));
            }

            // Each field dyke is made from courses of irregular split stones.
            // The joints run up the slope and each shoulder tapers under its cap.
            void Slab(V A,V B,double Base,double H,double Radius)
            {
                const V Along=B-A, Across=Z^Along.GetSafeNormal2D();
                const V P=(A+B)*.5+Z*Base;
                const int Shade=Crofts.Rng.RandRange(91,133);
                const double Cant=Crofts.Range(-.11,.11);
                const double Cut=Crofts.Range(.15,.34);
                const FVector2D Corners[]={{1.,Cut},{.76,1.},{-.69,1.},{-1.,.58},
                                           {-1.,-.53},{-.82,-1.},{.65,-1.},{1.,-.67}};
                for(int J=0;J<3;J++)
                {
                    const double Height=J==0?-.05:(J==1?.76:1.);
                    const double Scale=J==0?.88:(J==1?1.:.79);
                    const int Tone=Shade+8*J;
                    for(const FVector2D& C:Corners)
                    {
                        const V Side=Along*(C.X*.525)+Across*(C.Y*Radius);
                        V Point=P+Side*(Scale+Crofts.Range(-.06,.057));
                        Point+=Z*(H*(Height+Cant*C.X)+Crofts.Range(-.021,.021));
                        // Embed the whole foot of the lowest course on a cross-slope.
                        if(J==0 && Base<0.) Point.Z=FMath::Min(Point.Z,FloorAt(Point.X,Point.Y)-.09);
                        const V Normal=(Side.GetSafeNormal2D()+Z*(J==2?1.24:.03)).GetSafeNormal();
                        FieldWalls.Push(Point,Normal,FColor(Tone,Tone-1,Tone-10),FieldStone,Shade);
                    }
                    if(J) Stitch(FieldWalls,8);
                }
                const int Top=FieldWalls.Push(P+Z*(H+.006),Z,FColor(Shade+20,Shade+19,Shade+12),FieldStone,Shade);
                for(int I=0;I<8;I++) FieldWalls.Indices.Append({Top,Top-8+(I+1)%8,Top-8+I});
            }

            void Dyke(V Start,V End)
            {
                const V U=(End-Start).GetSafeNormal2D(), Side=Z^U;
                const int Runs=FMath::Max(1,FMath::RoundToInt((End-Start).Size2D()/3.1));
                auto GroundPoint=[](V P){P.Z=FloorAt(P.X,P.Y);return P;};
                const double Phase=Crofts.Range(0.,Circle);
                V A=GroundPoint(Start);
                for(int K=0;K<Runs;K++)
                {
                    const double T=(K+1.)/Runs;
                    const V B=GroundPoint(FMath::Lerp(Start,End,T)+Side*(FMath::Sin(T*UE_DOUBLE_PI)*
                        (.77*FMath::Sin(K*.26+Phase)+.23*FMath::Sin(K*.6))));
                    const V P=(A+B)*.5;
                    const double Grade=FMath::Abs(B.Z-A.Z);
                    if(Grade<1.42 && FMath::Abs(FloorAt(P.X,P.Y)-P.Z)<.21 &&
                       Site.Clear(P,2.52) && Site.Clear(A,1.27) && Site.Clear(B,1.27) && Crofts.Unit()>.061)
                    {
                        const bool Broken=Crofts.Unit()<.12;
                        const double Top=Broken?.54:.88+.115*Noise(P.X,P.Y,12.);
                        double Base=-.31;
                        for(int Row=0;Row<(Broken?2:3);Row++)
                        {
                            const double H=Row==0?.59:(Row==1 && !Broken?Top-.24-Base:Top-Base);
                            double S=0.;
                            while(S<1.)
                            {
                                double E=S+Crofts.Range(.17,.29);
                                if(E>.88) E=1.;
                                Slab(FMath::Lerp(A,B,S),FMath::Lerp(A,B,E),Base,
                                     H+Crofts.Range(-.017,.036),Crofts.Range(.36,.44)-.046*Row);
                                S=E;
                            }
                            Base+=H;
                        }
                        // Pack the centre with rubble so gaps between courses
                        // stay dark. Carry the collision along the same grade.
                        const V Along=(B-A)*.498;
                        FieldWalls.Block(P-Z*.22,Along,Side*.19,Top+.09,FColor(55,52,47),FieldStone);
                        const V R=Side*.29, Up=Z*(Top-.02);
                        const V Foot[4]={A-R,B-R,B+R,A+R};
                        for(int I=0;I<4;I++)
                        {
                            const V L=Foot[I],Q=Foot[(I+1)%4];
                            Obstacles.Quad(L-Z*.43,Q-Z*.43,Q+Up,L+Up,Stone);
                        }
                        Obstacles.Quad(A-R+Up,B-R+Up,B+R+Up,A+R+Up,Stone);
                        if(Broken)
                        {
                            // Fallen coping settles on the downhill shoulder.
                            const V Down=GroundPoint(P+Side).Z<GroundPoint(P-Side).Z ? Side : -Side;
                            for(int J=0;J<3;++J)
                            {
                                V Q=P+Down*(.65+.28*J)+U*(.59-.65*J);
                                V Normal;
                                Q.Z=FloorAt(Q.X,Q.Y,&Normal);
                                if(Normal.Z<.74 || !Site.Clear(Q,.56)) continue;
                                const auto Face=FRotationMatrix::MakeFromZX(Normal,U+Down*(J*.35));
                                const double Size=.31-.057*J;
                                Kit.Slope(J%2?TEXT("MossRockA"):TEXT("MossRockB"),Q-Z*(.12*Size),
                                          Face.Rotator(),V(Size*.73,Size,Size*.55));
                                ++Rocks;
                            }
                        }
                        if(Crofts.Unit()<.52)
                        {
                            const V Root=GroundPoint(P+Side*(Crofts.Unit()<.5?.55:-.55));
                            Crofts.Bush(Sprays[Patch(P)],Root-Z*.14,.91,.91,Crofts.Range(.91,1.61),33);
                            for(int J=-2;J<=2;J++) Reed(Root+U*(J*.39),Crofts.Range(.25,.59),.92);
                        }
                    }
                    A=B;
                }
            }

            void Fields(AActor* Owner,UMaterialInterface* Surface)
            {
                // Survey coordinates in metres east and south of the NW corner.
                // Boundaries turn at shared field corners. Gaps are cut at tracks.
                static constexpr int Runs[][4]={
                    { 20,755,126,719},{126,719,195,744},{195,744,260,812},
                    {126,719,111,802},{111,802,187,852},{187,852,260,812},
                    {111,802, 28,844},{ 28,844,126,935},{126,935,187,852},
                    {300,938,351,882},{351,882,404,849},{351,882,386,961},
                    {607,803,676,782},{676,782,734,832},{734,832,687,893},
                    {687,893,610,845},{687,893,730,976},{687,893,800,908},
                    {869,523,950,535},{950,535,913,626},{913,626,834,607},
                    {913,626,957,686},{955,692,893,727},{770,463,805,509},
                    {195,744,238,697},{238,697,292,710},{260,812,275,859},
                    {275,859,351,882},{275,859,243,929},{243,929,126,935},
                    {734,832,793,849},{793,849,800,908},{800,908,878,882},
                    {793,849,803,784},{803,784,892,817},{892,817,929,879}
                };
                for(const auto& Run:Runs)
                {
                    Dyke(V(500.-Run[1],Run[0]-500.,0.),V(500.-Run[3],Run[2]-500.,0.));
                    FieldWalls.Submit(Owner,Surface,false,true,false,false,46200.f);
                }

                // Scattered bare trees keep the lower crofts open to the sky.
                for(const auto& Run:Runs)
                {
                    const V P(500.-Run[1]+Crofts.Range(-3.,3.),Run[0]-500.+Crofts.Range(-3.,3.),0.);
                    if(!Site.Clear(P,4.) || Crofts.Unit()<.34) continue;
                    if(Noise(P.X,P.Y,21.)>.05) Crofts.CrownLeaves=&Sprays[Patch(P)];
                    Crofts.Oak(Thorns,Branches,P.X,P.Y,Crofts.Range(7.2,14.9),Survey::RoadDistance(P.X,P.Y)<12.);
                    Crofts.CrownLeaves=nullptr;
                    Branches.Submit(Owner,Surface,false,true,false,false,53000.f);
                }
            }

            void Plant(AActor* Owner,UMaterialInterface* Surface,UMaterialInterface* Leaves)
            {
                const double Begin=FPlatformTime::Seconds();
                Grove(false);
                Grove(true);
                Moor();
                Fields(Owner,Surface);
                Verges();
                Gardens(Owner,Surface);
                Scree();
                Underwood();
                // Instance scans and small plants. Only trunk and rock proxies,
                // field walls and the boles of the bare trees block the walker.
                Obstacles.Submit(Owner,Surface,true,false,false,true);
                Thorns.Submit(Owner,Surface,true);
                // At a cell corner, the nearest batch centre can still be 71 m away.
                for(auto& Brush:Sprays) Brush.Submit(Owner,Leaves,false,true,false,false,21200.f);
                // Keep shadows on the crowns and taller shrubs. Ground-level
                // shoots have baked dark roots and disappear with the sward.
                for(auto& Brush:LowBrush) Brush.Submit(Owner,Leaves,false,false,false,false,14500.f);
                for(auto& Grass:Litter) Grass.Submit(Owner,Surface,false,false,false,false,12700.f);
                UE_LOG(LogTemp,Display,TEXT("BLACKTHORN_WOODS %d conifers, %d ferns, %d boulders, %d tufts in %.0f ms"),
                       Trees,Ferns,Rocks,Tufts,(FPlatformTime::Seconds()-Begin)*1000.);
            }
        };
    }

    void Wilds(AActor* Owner,UMaterialInterface* Surface,UMaterialInterface* Leaves,
        FWorkshop& Kit,const TArray<Survey::FTownPlot>& Plots)
    {
        Understory::Woodland(Kit,Plots).Plant(Owner,Surface,Leaves);
    }
}
