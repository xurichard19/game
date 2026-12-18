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
                if(Gap>Limit) return false;
            }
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
                if(!OffRoad(P,Margin) || Survey::InCastle(P.X,P.Y,4.+Margin) || Survey::Court(P.X,P.Y) ||
                   (FMath::Abs(P.X-146.)<29. && FMath::Abs(P.Y-258.)<22.)) return false;
                const double Bank=Survey::RiverDistance(P.X,P.Y);
                return Bank>6.+Margin && !(FMath::Abs(P.X-Survey::FordNorth)<14. && Bank<21.);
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
            // The survey seeds run across all cells. Consume the same draws
            // at a new opening, but discard roots and their collision there.
            // Hollows::Build applies the same border to the instanced models.
            Batch OmittedRoots;
            Batch& AtRoot(V P,Batch& Normal)
            {
                return Survey::PortalMargin(P.X,P.Y)>-2.2 ? OmittedRoots : Normal;
            }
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

            // A flat triangle on a cut with a six metre drop has very
            // little soil. Leave its narrow lip to the escarpment pass.
            static bool Firm(V P,V Normal,double Limit)
            {
                return Normal.Z>=Limit && !CliffCell(P.X,P.Y);
            }

            void Boulder(V P,double Size)
            {
                // The six scans measure two metres across at unit scale, but have
                // quite different heights. Bury each one by its own height.
                static const FName Stones[]={TEXT("MossRockA"),TEXT("MossRockB"),TEXT("MossRockC"),
                                             TEXT("MossRockD"),TEXT("MossRockE"),TEXT("MossRockF")};
                static constexpr double Heights[]={.874,.773,1.043,1.662,.804,.915};
                if(!Site.Clear(P,1.12*Size+.43)) return;
                const int Id=Minerals.Rng.RandRange(0,5);
                const double Scale=Size*Minerals.Range(.71,1.21);
                const double H=Scale*Heights[Id];
                V N;
                P.Z=FloorAt(P.X,P.Y,&N)-.31*H;
                if(!Firm(P,N,.64)) return;
                const V Axis=(N+Z*.18).GetSafeNormal();
                const auto Face=FRotationMatrix::MakeFromZX(Axis,Radial(Circle*Minerals.Unit()));
                const V Dimensions(Size,Size*Minerals.Range(.82,1.1),Scale);
                if(!Seat(P,Face,.68*Dimensions.X,.76*Dimensions.Y,.27*H)) return;
                Kit.Slope(Stones[Id],P,Face.Rotator(),Dimensions);
                Rocks++;
            }

            void Fronds(V P,double Size)
            {
                static const FName Sprouts[]={TEXT("FernA"),TEXT("FernB"),TEXT("FernC"),TEXT("FernD")};
                if(!Site.Clear(P,Size*.28)) return;
                V Normal;
                P.Z=FloorAt(P.X,P.Y,&Normal)-.04*Size;
                if(!Firm(P,Normal,.51)) return;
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
                if(!Firm(P,Normal,.54)) return;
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
                else Bracken.Grass(AtRoot(P,Litter[Patch(P)]),P,Normal,Size,Heath);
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
                        if(!Firm(Toe,Up,.81)) continue;
                        const auto Face=FRotationMatrix::MakeFromZX(Up,Radial(Circle*Bracken.Unit()));
                        const double Width=Bracken.Range(.72,1.24);
                        if(Seat(Toe,Face,.28*Width,.12*Width,.013))
                            Kit.Slope(TEXT("WyndLeaves"),Toe,Face.Rotator(),V(Width));
                    }
                }
                if(NearTrack && Bracken.Unit()<.42 && Site.Clear(P,.75))
                {
                    P.Z=FloorAt(P.X,P.Y)-.1;
                    Bracken.Bush(AtRoot(P,LowBrush[Patch(P)]),P,.7,.65,Size*.65,18);
                }
            }

            void Grove(bool Distant)
            {
                static const FName Conifers[]={TEXT("PineA"),TEXT("PineB"),TEXT("PineC"),TEXT("PineD")};
                // Sample the canopy on a jittered lattice. Preserve the dense
                // stands beside woodland paths when thinning the outer hills.
                struct FSite { V Position; double Density; };
                TArray<FSite> GroveSites,Verge;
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
                        if(P.SizeSquared2D()>1050.*1050. || Survey::RiverDistance(A,B)<12.) continue;
                        const double Density=Survey::Canopy(P);
                        const double Weight=Fade(.17,.77,Density+.38*Noise(A,B,132.));
                        if(Canopy.Unit()>Weight*Fade(1050.,710.,Radius)) continue;
                        GroveSites.Add({P,Density});
                    }
                    else
                    {
                        if(!Site.Clear(P,1.48)) continue;
                        const double Density=Survey::Canopy(P);
                        const double Chance=.974*Fade(.15,.74,Density);
                        if(Canopy.Unit()>Chance) continue;
                        auto& SelectedSites=Survey::RoadDistance(A,B)<13. ? Verge : GroveSites;
                        SelectedSites.Add({P,Density});
                    }
                }
                const int Capacity=Distant?15100:7900;
                int Slots=FMath::Max(0,Capacity-Trees-Verge.Num());
                while(GroveSites.Num()>Slots)
                    GroveSites.RemoveAtSwap(Canopy.Rng.RandRange(0,GroveSites.Num()-1),1,EAllowShrinking::No);
                GroveSites.Append(Verge);
                // Each near trunk has eight collision quads. Far trees only draw.
                if(!Distant) Obstacles.Reserve(32*GroveSites.Num(),16*GroveSites.Num());
                Flora Driftwood(12017);
                for(const auto& SiteInfo:GroveSites)
                {
                    V P=SiteInfo.Position;
                    V Up;
                    P.Z=FloorAt(P.X,P.Y,&Up);
                    // Shallow rooted windbreaks on high ridges give way to tighter
                    // stands of vigorous, older pines in the shelter of the glens.
                    if(!Firm(P,Up,.69)) continue;
                    const double Shelter=Fade(.63,.98,Up.Z)*Fade(.08,.62,SiteInfo.Density);
                    const double Tall=Canopy.Range(.54,1.09)+.29*Shelter+.19*Noise(P.X,P.Y,46.);
                    const double Spread=Tall*Canopy.Range(.88,1.24)+(Distant?.34:0.);
                    V Base=P;
                    P.Z-=.21*Tall+.32*(1.-Up.Z);
                    // In the shelter of a stand the firs grow straight and
                    // shed their lowest branches. On exposed ribs the lean
                    // follows the prevailing gust in FirWind, with local eddies.
                    const double Turn=Canopy.Range(-180.,180.);
                    int Form=Canopy.Rng.RandRange(0,3);
                    const double Exposure=1.-Shelter;
                    if(Form==3 && Shelter>.91 && Tall>1.13) Form=0;
                    if(Form==0 && Exposure>.69) Form=2;
                    const double Heading=(Form==1 || Form==2) ? 171. : -9.;
                    const double Yaw=Heading+Turn*(1.-.72*Exposure);
                    Kit.Add(Conifers[Form],P,Yaw,V(Spread,Spread,Tall));
                    ++Trees;
                    if(Distant) continue;
                    AtRoot(P,Obstacles).Rod(P-Z*.47,P+Z*(5.6*Tall),.23*Spread,.15*Spread,Bark,TreeBark,8);
                    const V Side=Radial(Bracken.Unit()*Circle);
                    const double Road=Survey::RoadDistance(P.X,P.Y);
                    const bool NearTrack=Road<12.;
                    // Exposed roots continue off the path. Follow the soil
                    // plane on the lee slope, shrinking the apron as it steepens.
                    if(Up.Z>.77 && Spread>.56)
                    {
                        const V Flow=Side+V(Up.X,Up.Y,0.)*1.46;
                        const auto Frame=FRotationMatrix::MakeFromZX(Up,Flow);
                        const double R=FMath::Clamp(Spread,.65,1.26)*FMath::Min(1.,Up.Z/.91);
                        const double Width=R*Driftwood.Range(.73,1.);
                        Base.Z-=.023;
                        if(Seat(Base,Frame,.94*R,.94*Width,.103))
                            Roots.Emplace(Frame.ToQuat(),Base*100.,V(R,Width,Tall));

                        // A crescent of needles and twig litter catches on
                        // the roots. Seat it independently across steep folds.
                        if(Road<7. && Driftwood.Unit()<.57)
                        {
                            const V Across=Frame.GetUnitAxis(EAxis::Y);
                            V Toe=Base+Frame.GetUnitAxis(EAxis::X)*(.76*R)+Across*Driftwood.Range(-.34,.34);
                            const double Scale=Driftwood.Range(.61,.98);
                            V Normal;
                            Toe.Z=FloorAt(Toe.X,Toe.Y,&Normal);
                            const auto Tangent=FRotationMatrix::MakeFromZX(Normal,Across);
                            if(Firm(Toe,Normal,.83) && Site.Clear(Toe,.67*Scale) &&
                               Seat(Toe,Tangent,.64*Scale,.32*Scale,.012))
                                Duff.Emplace(Tangent.ToQuat(),Toe*100.,V(Scale));
                        }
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
                if(!Firm(P,Up,.79)) return;
                const double Spread=H*Fallow.Range(.99,1.28);
                const double Yaw=Fallow.Range(0.,360.);
                const bool Slender=Fallow.Unit()<.56 || Survey::RoadDistance(P.X,P.Y)<4.3*Spread;
                Kit.Add(Slender?TEXT("PineC"):TEXT("PineD"),P,Yaw,V(Spread,Spread,H));
                if(H>.43) AtRoot(P,Obstacles).Rod(P-Z*.22,P+Z*(5.6*H),.21*Spread,.14*Spread,Bark,TreeBark,7);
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
                    if(!Firm(Base,Up,.65)) continue;
                    Fallow.Bush(AtRoot(Base,Sprays[Patch(Base)]),Base,Radius,Radius*.84,Radius*Fallow.Range(.78,1.53),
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
                    if(!Firm(P,Up,.60)) continue;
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
                        Fallow.CrownLeaves=&AtRoot(P,Sprays[Patch(P)]);
                        Fallow.Oak(AtRoot(P,Thorns),AtRoot(P,Branches),P.X,P.Y,Fallow.Range(7.4,13.8),false);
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

            int ScarpBeds=0,ChipsPlaced=0;
            const V FlowAxis{.085,-.038,1.}; // M_Moor and M_Inn use this plane.
            const V CrownTor{277.,-13.,0.}; // Survey::Elevation

            // Shallowly dipping basalt flows. In the lower colonnade,
            // cooling joints are nearly normal to the flow surface.
            // The broken upper zone has shorter, less regular sections.
            void Basalt(V P,V Out,V Scale,double Ceiling)
            {
                static const FName Beds[]={TEXT("ValeCragA"),TEXT("ValeCragB"),TEXT("ValeCragC")};
                const double Level=(P|FlowAxis)+3.*Noise(P.X,P.Y,36.);
                const double Layer=Level/33.-FMath::FloorToDouble(Level/33.);
                const double Broken=Fade(.53,.84,Layer);
                const double Warp=Noise(P.X,P.Y,21.);
                const int Id=Broken>.48 ? 1 : (Warp<-.045 ? 2 : 0);
                // Compensate for the lean already modelled into each
                // ValeCrags.py shell before turning it to face the valley.
                static constexpr double Lean[]={-.14,.16,-.27};
                const V Local(-.062*Scale.X,Lean[Id]*Scale.Y,Scale.Z);
                const V Joint=FlowAxis+(Z^Out)*((.12+.52*Broken)*Warp);
                const FQuat Q=FRotationMatrix::MakeFromZX(Joint,Out).ToQuat()*
                    FRotationMatrix::MakeFromZX(Local,X).ToQuat().Inverse();
                // ValeCrag bounds are 8 x 14 x 20 m. Even a tilted top
                // corner must stay below the sightline over the parapet.
                const V Vertical=Q.UnrotateVector(Z).GetAbs();
                const double Rise=Vertical|V(4.*Scale.X,7.*Scale.Y,10.*Scale.Z);
                P.Z=FMath::Min(P.Z,Ceiling-Rise);
                Kit.Slope(Beds[Id],P,Q.Rotator(),Scale);
                ++ScarpBeds;
            }

            // The small split plates share finish 48 and its bedding plane
            // with the cliffs. Orient the broken front downslope. Check the
            // corners as well as the centre where a ledge spans a sharp fold.
            bool Plate(V P,V Up,double Length,double Depth,double Height,bool Stepped,bool Foundation=false)
            {
                static const FName Faces[]={TEXT("ValeShelfA"),TEXT("ValeShelfB")};
                const double Gap=1.24*Length+.29*Depth;
                if(!Site.Clear(P,Gap))
                {
                    // Masonry can rest directly on bedrock. Only enter
                    // the curtain's planting setback, never a house plot.
                    if(!Foundation || Survey::RoadDistance(P.X,P.Y)<=Gap || Survey::Court(P.X,P.Y) ||
                       Site.Occupied[GardenMask::Cell(P.X)*GardenMask::Side+GardenMask::Cell(P.Y)]!=2)
                        return false;
                }
                const auto Frame=FRotationMatrix::MakeFromZX(Up,FlowAxis^Up);
                if(!Seat(P,Frame,1.02*Length,.59*Depth,.25*Height)) return false;
                const V End=Frame.GetUnitAxis(EAxis::X)*(.83*Length);
                const V Side=Frame.GetUnitAxis(EAxis::Y)*(.44*Depth);
                for(const V Corner:{P+End+Side,P-End+Side,P+End-Side,P-End-Side})
                    if(Corner.Z-FloorAt(Corner.X,Corner.Y)>.24*Height) return false;
                Kit.Slope(Faces[Stepped?1:0],P-Up*(.14*Height),Frame.Rotator(),V(Length,Depth,Height));
                ++ChipsPlaced;
                return true;
            }

            // Seat rockfall on benches below a steep headwall. Reserve a
            // full scan for the large block. One tapered scatter replaces a
            // separate high-resolution scan for every small fragment.
            bool Talus(Flora& Fall,V P,V Up)
            {
                static const FName Chips[]={TEXT("MossRockA"),TEXT("MossRockB"),TEXT("MossRockC")};
                const V Down=Up.GetSafeNormal2D(),Side=Z^Down;
                if(FloorAt(P.X-Down.X*5.,P.Y-Down.Y*5.)<=P.Z+5.) return false;
                const int Count=Fall.Rng.RandRange(2,5);
                for(int K=0;K<Count;++K)
                {
                    V Base=P+Down*(K*.91)+Side*Fall.Range(-1.23,1.23);
                    V Normal;
                    Base.Z=FloorAt(Base.X,Base.Y,&Normal);
                    const double R=Fall.Range(.24,.69)*(1.+K*.19);
                    if(Normal.Z<.79 || Base.Z>P.Z+.6 || !Site.Clear(Base,R*1.6)) continue;
                    const auto Frame=FRotationMatrix::MakeFromZX(Normal,Side+Down*Fall.Range(-.7,.7));
                    if(!Seat(Base,Frame,.71*R,.64*R,.22*R)) continue;
                    const int Chip=Fall.Rng.RandRange(0,2);
                    const double Depth=R*Fall.Range(.63,1.03);
                    if(K==Count-1 && R>.67)
                        Kit.Slope(Chips[Chip],Base-Z*(.12*R),Frame.Rotator(),V(R,Depth,.82*R));
                    else
                        Kit.Slope(TEXT("ValeSpall"),Base-Normal*(.055*R),Frame.Rotator(),V(.77*R,Depth,(.57+.09*Chip)*R));
                    ++ChipsPlaced;
                }
                return true;
            }

            void CrownAndLedge()
            {
                // Trace the flanks of the Crown tor at three levels within
                // the dipping flow. Bury the backs in the uphill side. A
                // missing contour or a grassy shoulder breaks the outcrop.
                Flora Tor(9431);
                for(double Level:{164.,175.,184.})
                for(double A=Tor.Range(0.,.15);A<Circle;A+=Tor.Range(.17,.29))
                {
                    const V Ray=Radial(A);
                    const double Target=Level+Tor.Range(-1.6,1.6);
                    for(double R=4.;R<35.;R+=.75)
                    {
                        V P=CrownTor+Ray*R;
                        P.Z=Target-((P-CrownTor)|FlowAxis);
                        if(FloorAt(P.X,P.Y)>P.Z) continue;
                        const V Root=P-Ray*2.5,Toe=P+Ray*3.5;
                        const double Drop=P.Z-FloorAt(Toe.X,Toe.Y);
                        if(Drop<1.65 || FloorAt(Root.X,Root.Y)<P.Z) continue;
                        if(!Site.Clear(P,6.)) break;
                        const double Height=FMath::Clamp(Drop+12.,14.,23.);
                        const double Width=FMath::Clamp(R*.053,.44,1.05);
                        const double Head=P.Z+Tor.Range(4.8,7.6);
                        Basalt(P+Ray*.68,Ray,V(Tor.Range(.82,1.13),Width,Height*.05),Head);
                        break;
                    }
                }
                // The hairpin cuts through a spur. Its outer crest stands
                // seven metres above the road, so the low parapet beds miss
                // this face. Carry the same joints across the cut to the tor.
                const V SouthWest=V(-.78,-.63,0.).GetSafeNormal();
                Basalt({257.7,-34.3,149.},SouthWest,{.88,.77,1.13},160.3);
                Basalt({253.5,-30.7,149.},SouthWest,{1.02,.92,1.35},162.2);
                Basalt({250.1,-26.4,145.},SouthWest,{.85,.71,1.47},159.7);
                // Shorter broken ends of the spur face the path. Seat them
                // behind the parapet, overlapping the long outer columns.
                Basalt({260.4,-31.6,153.9},-SouthWest,{.54,.53,.46},158.5);
                Basalt({256.9,-28.1,154.7},-SouthWest,{.58,.57,.51},160.1);
                Basalt({253.6,-24.3,154.2},-SouthWest,{.51,.58,.48},159.4);
                Basalt({250.6,-20.1,152.7},-SouthWest,{.46,.47,.39},156.7);
                Basalt({264.3,-22.1,174.},SouthWest,{.75,.76,.91},183.6);
                Basalt({261.9,-16.9,174.},SouthWest,{.84,.84,1.17},186.3);
                // The western cut exposes the same joints on both sides of the
                // road. Across the saddle, keep the low rim open to St Orra's.
                Flora Lip(77249),Scarp(7326);
                for(const auto& S:Survey::Streets())
                {
                    if(!Survey::UpperWalk(S) || S.A.Y< -69.) continue;
                    const V Run=S.B-S.A,Out=(Z^Run).GetSafeNormal();
                    const double Length=Run.Size2D();
                    const V Along=Run/Length;
                    for(double T=Lip.Range(1.,4.);T<Length;T+=Lip.Range(4.1,7.3))
                    {
                        const V Path=S.A+Along*T;
                        const bool West=S.A.Y<0.;
                        if(West)
                        {
                            const V Crest=Path-Out*11.;
                            const double Rise=FloorAt(Crest.X,Crest.Y)-Path.Z;
                            if(Rise>9.)
                            {
                                const double Height=FMath::Min(Rise+3.,Scarp.Range(19.,31.));
                                const V Root=Path-Out*Scarp.Range(6.8,7.7);
                                Basalt(Root+Z*(Height*.5-1.),Out,V(.92,Scarp.Range(.86,1.21),Height*.05),
                                       Path.Z+Rise+1.2);
                            }
                        }
                        const V Toe=Path+Out*9.;
                        const double Drop=Path.Z-FloorAt(Toe.X,Toe.Y);
                        if(Drop<6.) continue;
                        double Reach=3.;
                        while(Reach<8. && FloorAt(Path.X+Reach*Out.X,Path.Y+Reach*Out.Y)>Path.Z-3.)
                            Reach+=.5;
                        const V Edge=Path+Out*(Reach+(West?1.14:.49));
                        const double Height=FMath::Min(Drop+4.,Lip.Range(12.,25.));
                        // Limit the inward extent, even on the hairpins.
                        const double Width=FMath::Min(Lip.Range(2.3,4.4),Reach-1.6);
                        const double Top=Path.Z-Lip.Range(.43,1.11)+(West?2.17:0.);
                        Basalt(Edge,Out,V(Width*(West?.32:.25),Lip.Range(.82,1.23),Height*.05),Top);
                    }
                }
            }

            // The west postern opens over a cleft in the keep bench.
            // Follow the break in slope on the opposite bank and along its
            // return walls. The pack road cuts across the head of the cleft,
            // so its lip can be much higher than the bed a few metres away.
            void PosternScarp()
            {
                Flora Joint(94023),Fall(7138);
                const V Lip=Survey::Postern();
                auto Expose=[&](V Start,V Inward,double Reach)
                {
                    V Face=V::ZeroVector,Up=V::UpVector;
                    double Steepest=4.;
                    for(double D=0.;D<Reach;D+=1.)
                    {
                        V P=Start+Inward*D;
                        const V High=P+Inward*3.,Low=P-Inward*3.;
                        const double Rise=FloorAt(High.X,High.Y)-FloorAt(Low.X,Low.Y);
                        if(Rise<Steepest || !Site.Clear(P,3.3)) continue;
                        V Normal;
                        P.Z=FloorAt(P.X,P.Y,&Normal);
                        if(Normal.Z>.77 || (Normal|Inward)>-.32) continue;
                        Face=P;
                        Up=Normal;
                        Steepest=Rise;
                    }
                    if(Steepest<=4.) return;
                    const V Out=Up.GetSafeNormal2D();
                    // Bury the back of every exposed bed. Reserve the
                    // projected width of the entire piece below the road.
                    const double Room=Survey::RoadDistance(Face.X,Face.Y);
                    const double Size=FMath::Min((Room-.8)/15.,Joint.Range(.61,1.12));
                    const V Scale=V(.93,1.08,FMath::Clamp(Steepest*.075,.48,1.22))*Size;
                    const V Back=Face-Out*(1.28*Scale.X);
                    if(FloorAt(Back.X,Back.Y)<Face.Z+.4*Scale.Z) return;
                    Basalt(Back,Out,Scale,FMath::Min(Face.Z+4.7,Lip.Z+1.7));

                    // Expose a step of small layers and a fan of loose
                    // fragments where a wash actually flattens out.
                    for(double D=2.;D<=13.;D+=Joint.Range(.93,1.74))
                    {
                        V P=Face+Out*D+(Z^Out)*Joint.Range(-1.9,1.9);
                        V N;
                        P.Z=FloorAt(P.X,P.Y,&N);
                        if(P.Z>Face.Z || !Site.Clear(P,2.)) continue;
                        if(N.Z>.79)
                        {
                            if(Talus(Fall,P,N)) break;
                        }
                        else if(N.Z>.41)
                        {
                            const double R=Joint.Range(.72,1.48);
                            Plate(P,N,1.12*R,.84*R,.87*R,Joint.Unit()<.6);
                        }
                    }
                };
                for(double U=-48.;U<52.;U+=Joint.Range(3.9,7.6))
                    Expose(Lip+X*U-Y*25.,-Y,45.);
                for(double S:{-1.,1.})
                for(double D=14.;D<44.;D+=Joint.Range(3.4,6.1))
                    Expose(Lip-Y*D+X*(14.*S),X*S,42.);

                // The roadhead is a high cross-cut above the platform. One
                // crest sample leaves the entire lower face as bare terrain.
                // Follow the actual contour at each change of bedding. Seat
                // the rear of the rock in the bank even on the two returns.
                Flora Beds(31167);
                for(double Band:{92.,101.,110.,119.,124.})
                for(double U=-24.+Beds.Range(0.,4.);U<36.;U+=Beds.Range(3.15,5.74))
                {
                    const double H=Band+Beds.Range(-1.96,1.63);
                    const double N=Lip.X+U;
                    for(double D=14.;D<52.;D+=.5)
                    {
                        const double E=Lip.Y-D;
                        const double Lower=FloorAt(N,E+.5),Upper=FloorAt(N,E);
                        if(Lower>H || Upper<H || Upper-Lower<.32) continue;
                        V P(N,E+.5*(Upper-H)/(Upper-Lower),H);
                        V Up;
                        FloorAt(P.X,P.Y,&Up);
                        if(Up.Z>.78 || Up.Y<.24) break;
                        const V Out=(Up.GetSafeNormal2D()+Y*.66).GetSafeNormal2D();
                        const double Clear=Survey::RoadDistance(P.X,P.Y);
                        if(Clear<2.85 || D<16.5) break;
                        const double Long=Beds.Range(.59,.99),Tall=Beds.Range(.52,.87);
                        const double Deep=Beds.Range(.82,1.23);
                        const V Back=P-Out*(Deep*Beds.Range(.53,1.39));
                        if(FloorAt(Back.X,Back.Y)<P.Z+.29) break;
                        // Keep even the tips below the path. The block is
                        // buried at its root and stands proud at the break.
                        Basalt(Back,Out,V(Deep,Long,Tall),FMath::Min(126.65,H+Tall*10.6));
                        break;
                    }
                }

                // Shorter shelves below the two curtain returns. These bays
                // are reserved against planting so trace the uphill break
                // from the cut itself, without putting rock on the platform.
                for(double Side:{-1.,1.})
                for(double Level:{103.,112.,119.,125.})
                {
                    auto Return=[&](V Start,V In,double Distance)
                    {
                        const double H=Level+Beds.Range(-1.7,1.3);
                        for(double T=.5;T<Distance;T+=.5)
                        {
                            V P=Start+In*T;
                            const V Prev=P-In*.5;
                            const double A=FloorAt(Prev.X,Prev.Y),B=FloorAt(P.X,P.Y);
                            if(A>H || B<H || B-A<.4) continue;
                            P-=In*(.5*(B-H)/(B-A));
                            P.Z=H;
                            if(FMath::Abs(P.X-Lip.X)<13.4 || Lip.Y-P.Y<.83 ||
                               Survey::RoadDistance(P.X,P.Y)<2.) return;
                            V Up;
                            FloorAt(P.X,P.Y,&Up);
                            const V Out=(Up.GetSafeNormal2D()-In*.5).GetSafeNormal2D();
                            const V Back=P-Out*.85;
                            if(FloorAt(Back.X,Back.Y)<H+.32) return;
                            const double Tall=Beds.Range(.49,.73);
                            const V Scale(Beds.Range(.68,1.06),Beds.Range(.57,.84),Tall);
                            Basalt(Back,Out,Scale,FMath::Min(129.12,H+10.8*Tall));
                            return;
                        }
                    };
                    for(double Offset=14.;Offset<36.;Offset+=Beds.Range(3.2,5.4))
                        Return(Lip+X*(Side*Offset)-Y*21.,Y,21.);
                    for(double Depth=4.;Depth<20.;Depth+=Beds.Range(3.1,5.3))
                        Return(Lip-Y*Depth+X*(Side*9.),X*Side,28.);
                }
            }

            // The two-metre ground grid is sparse in plan on the cliff walk.
            // A cell on the gorge wall can span many metres vertically. Sample
            // each half by surface area so the rocks cover the face, not just
            // the lip. These embedded outcrops sit outside the walkable ground.
            void Escarpments()
            {
                Flora Fault(81643),Fall(91037),Shelf(31126);
                int TuftsPlaced=0;
                for(int I=-496;I<496;I+=2)
                for(int J=-496;J<496;J+=2)
                for(int Half=0;Half<2;++Half)
                {
                    // Two stratified samples per cell, rooted on the local triangle.
                    double U=Fault.Range(.03,1.97),W=Fault.Range(.03,1.97);
                    if((U>W)!=(Half==0)) Swap(U,W);
                    if(InGorge(I,J) && CliffCell(I,J)) W=2.-W;
                    V Up,P(I+U,J+W,0.);
                    P.Z=FloorAt(P.X,P.Y,&Up);
                    const bool Gorge=InGorge(P.X,P.Y);
                    if(Up.Z>(Gorge?.989:.855) || P.Z<18. || !Site.Clear(P,1.1)) continue;
                    const double Band=Noise(P.X-FlowAxis.X*P.Z,P.Y-FlowAxis.Y*P.Z,17.);
                    // On slopes too steep for turf but too shallow for a
                    // cliff, expose the edges of slabs along the same dip.
                    if(Up.Z>=(Gorge?.52:.43) && Up.Z<.655)
                    {
                        if(Band<-.08 || Shelf.Unit()>.17+.26*Band) continue;
                        const double R=Shelf.Range(.54,1.47);
                        Plate(P,Up,1.09*R,.67*R,.85*R,Band>.16);
                        continue;
                    }
                    if(Up.Z>.53)
                    {
                        if(Up.Z>.79 && Fall.Unit()<(Gorge?.45:.075) && Talus(Fall,P,Up)) continue;
                        // Thin strips of turf take root on the benches, never
                        // on the vertical walls. Seat the entire root mat.
                        if(Up.Z>.855 || Band<-.13 || Fault.Unit()>(Gorge?.6:.093)) continue;
                        const auto Frame=FRotationMatrix::MakeFromZX(Up,Z^Up);
                        const double R=Fault.Range(.49,1.08);
                        if(!Seat(P,Frame,1.07*R,.46*R,.045)) continue;
                        Sward.Emplace(Frame.ToQuat(),(P-Z*.01)*100.,V(R,.93*R,Fault.Range(.69,1.37)));
                        if(Gorge && Band>.06)
                            Fault.Bush(AtRoot(P,LowBrush[Patch(P)]),P,.69*R,.74*R,Fault.Range(.38,.79),11);
                        ++TuftsPlaced;
                        continue;
                    }
                    // The summit has its own continuous joint exposures below.
                    if(P.Z>158. && V::DistSquared2D(P,CrownTor)<35.*35.) continue;
                    const double Area=FMath::Min(2./Up.Z,24.);
                    if(Up.Z<(Gorge?.52:.43) && Fault.Unit() < Area*(Gorge?.013:.0035)*(.91+1.31*Band))
                    {
                        // Bound a whole block against the road in three
                        // dimensions. A path directly above a sheer face can
                        // still have a full-height bed far below its parapet.
                        double Room=Survey::RoadDistance(P.X,P.Y),Ceiling=P.Z+20.;
                        if(Room<15.)
                        {
                            Room=15.;
                            for(const auto& S:Survey::Streets())
                            {
                                const double Pad=15.+S.Half;
                                if(P.X<FMath::Min(S.A.X,S.B.X)-Pad || P.X>FMath::Max(S.A.X,S.B.X)+Pad ||
                                   P.Y<FMath::Min(S.A.Y,S.B.Y)-Pad || P.Y>FMath::Max(S.A.Y,S.B.Y)+Pad)
                                    continue;
                                Room=FMath::Min(Room,FMath::PointDistToSegment(P,S.A,S.B)-S.Half);
                                if(!Survey::UpperWalk(S)) continue;
                                const V Run=S.B-S.A;
                                const V Near=S.A+Run*FMath::Clamp(((P-S.A)|Run.GetSafeNormal2D())/Run.Size2D(),0.,1.);
                                if(V::Dist2D(P,Near)<15. && ((P-Near)|(Z^Run))>0.)
                                    Ceiling=FMath::Min(Ceiling,Near.Z-1.);
                            }
                        }
                        const double Size=FMath::Min(Fault.Range(.72,1.24),(Room-1.)/15.);
                        if(Size>.24 && Site.Clear(P,Size*3.))
                        {
                            const V Scale=V(Fault.Range(.69,.96),Fault.Range(.94,1.32),Fault.Range(.73,1.03))*Size;
                            const V Out=Up.GetSafeNormal2D();
                            Basalt(P-Out*(2.14*Scale.X),Out,Scale,Ceiling);
                        }
                    }
                }
                CrownAndLedge();
                PosternScarp();
                UE_LOG(LogTemp,Display,TEXT("VALE_SCARPS %d beds, %d slabs, %d grass mats"),ScarpBeds,ChipsPlaced,TuftsPlaced);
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
                    if(!Firm(P,Up,.67) || Up.Z>.965) continue;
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
                    if(!Firm(Root,N,.78)) continue;
                    const double H=Height*Spread*Fallow.Range(.74,1.13);
                    Batch& Growth=AtRoot(Root,LowBrush[Patch(Root)]);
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
                        Bracken.Bush(AtRoot(P,Sprays[Patch(P)]),P,.89,.86,Bracken.Range(.53,1.15),21);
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
                                Bracken.Bush(AtRoot(P,LowBrush[Patch(P)]),V(P.X,P.Y,FloorAt(P.X,P.Y)-.08),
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
                        Bracken.Bush(AtRoot(P,Sprays[Patch(P)]),P,1.05,.94,Bracken.Range(.47,1.21),24);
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
                if(!Firm(P,N,.71)) return;
                const auto Frame=FRotationMatrix::MakeFromZX(N,Along);
                const bool Frond=Shade && Winds.Unit()<.51;
                const double Width=Size*Winds.Range(.81,1.18);
                const double H=Size*Winds.Range(.59,.96);
                if(!Frond && !Seat(P,Frame,.67*Width,.23*Size,.077*H)) return;
                (Frond?FrondFans:Bent).Emplace(Frame.ToQuat(),P*100.,V(Width,Size,H));
            }

            // Trace the intersection of one dipping lava flow and the
            // hillside, thinning the edge into turf at either end. Each
            // new station is corrected down the slope to the same horizon.
            void Shelves(Flora& Erosion,V P,V Up,bool Scoured=false)
            {
                const double Scale=Scoured?Erosion.Range(.83,1.84):Erosion.Range(.66,1.29);
                const int Reach=Scoured?Erosion.Rng.RandRange(1,3):Erosion.Rng.RandRange(1,2);
                bool Shed=!Scoured || Erosion.Unit()<.27;
                for(int Direction:{1,-1})
                {
                    V Q=P,N=Up;
                    double Previous=Scale;
                    for(int I=Direction>0?0:1;I<=Reach;++I)
                    {
                        const double R=Scale*(1.-.48*FMath::Square(double(I)/Reach))*Erosion.Range(.84,1.15);
                        if(I)
                        {
                            Q+=(FlowAxis^N).GetSafeNormal()*((Previous+R)*Direction*.91);
                            Q.Z=FloorAt(Q.X,Q.Y,&N);
                            if(!Firm(Q,N,.24) || (N|Up)<.76) break;
                            const V Fall=N/N.Z-FlowAxis;
                            const double Offset=(Q-P)|FlowAxis;
                            Q+=Fall*FMath::Clamp(Offset/FMath::Max(.045,Fall.SizeSquared()),-.48,.48);
                            Q.Z=FloorAt(Q.X,Q.Y,&N);
                            if(!Firm(Q,N,.24) || N.Z>.986 || (N|Up)<.76 ||
                                FMath::Abs((Q-P)|FlowAxis)>.42*Scale) break;
                        }
                        Previous=R;
                        const double Dip=Fade(.97,.58,N.Z);
                        // Soil covers stretches of the bed, leaving irregular
                        // groups of broken caps instead of a continuous wall.
                        const double Soil=Fade(-.38,.51,Noise(Q.X,Q.Y,5.6)+.48*Noise(Q.Y,Q.X,2.3));
                        const double Height=FMath::Min(1.22,R*(.29+.57*Dip))*(1.-.61*Soil);
                        const double Depth=R*Erosion.Range(.68,1.18);
                        const bool Step=Erosion.Unit()<.31+.47*Dip;
                        if(Soil>.81 || !Plate(Q,N,R*(1.-.31*Soil),Depth,Height,Step))
                            continue;
                        if(Shed || Erosion.Unit()>.57) continue;
                        // One fractured section sheds a widening fan. Stop
                        // at the next bench or where the gradient reverses.
                        Shed=true;
                        const V Down=N.GetSafeNormal2D(),Strike=Z^Down;
                        double Last=Q.Z;
                        for(int J=0;J<3;++J)
                        {
                            const double Run=R*Erosion.Range(.74,1.12)+J*1.19;
                            V Toe=Q+Down*Run+Strike*(Run*Erosion.Range(-.39,.39));
                            V Normal;
                            Toe.Z=FloorAt(Toe.X,Toe.Y,&Normal);
                            if(Toe.Z>=Last) break;
                            Last=Toe.Z;
                            const double Size=Erosion.Range(.62,.92)*(1.-J*.21);
                            if(!Firm(Toe,Normal,.64) || !Site.Clear(Toe,Size+.27)) continue;
                            const auto Frame=FRotationMatrix::MakeFromZX(Normal,Strike+Down*Erosion.Range(-.6,.6));
                            if(!Seat(Toe,Frame,.94*Size,.65*Size,.13*Size)) continue;
                            Kit.Slope(TEXT("ValeSpall"),Toe-Normal*(.06*Size),Frame.Rotator(),
                                      V(Size,.95*Size,.57*Size));
                        }
                    }
                }
            }

            // Long unmown banks below the hill farms and along the old cuts
            // into the western ridge. The exposed beds run across each bank.
            // Broom and bracken gather in pockets of soil between courses.
            void Braes()
            {
                struct FBank { double North,East,Depth,Width; };
                static constexpr FBank Banks[]={
                    {-257.,-206.,29.,37.}, {-293.,-292.,31.,31.}, {-385.,258.,37.,31.},
                    {15.,-180.,18.,17.}, {120.,-232.,31.,36.}, {235.,-90.,25.,21.},
                    {216.,-296.,33.,43.}, {-188.,282.,38.,25.}
                };
                // Exposed shoulders above the cart track, old quarry,
                // watchtower road and forest pass. Follow the broken edge
                // of each bed, leaving the hollows and the fields open.
                static constexpr FBank Shoulders[]={
                    {-315.,-161.,37.,32.}, {-339.,-231.,26.,31.}, {-381.,213.,33.,44.},
                    {-339.,282.,24.,27.}, {-235.,314.,32.,34.}, {17.,256.,34.,27.},
                    {195.,-207.,22.,24.}, {188.,-75.,34.,32.}, {158.,-329.,43.,39.},
                    {136.,-230.,24.,27.}, {6.,-191.,17.,16.}
                };
                Flora Cuts(19671);
                for(const auto& Bank:Shoulders)
                for(double A=-Bank.Depth;A<Bank.Depth;A+=5.)
                for(double B=-Bank.Width;B<Bank.Width;B+=5.)
                {
                    if(FMath::Square(A/Bank.Depth)+FMath::Square(B/Bank.Width)>1.) continue;
                    V P(Bank.North+A+Cuts.Range(-2.5,2.5),Bank.East+B+Cuts.Range(-2.5,2.5),0.);
                    V Up;
                    P.Z=FloorAt(P.X,P.Y,&Up);
                    if(!Firm(P,Up,.24) || Up.Z>.97 || !Site.Clear(P,1.78)) continue;
                    const double Level=(P|FlowAxis)+1.65*Noise(P.X,P.Y,22.);
                    const double Layer=FMath::Abs(Level-6.6*FMath::RoundToDouble(Level/6.6));
                    if(Layer<.55+1.29*Fade(.91,.42,Up.Z)+Noise(P.X,P.Y,13.))
                        Shelves(Cuts,P,Up,true);
                }
                // The western watch and eastern curtain were cut straight
                // into the rock. Carry short ledges under the battered foot
                // where tree and shrub planting stops short of the wall.
                static constexpr FBank Foundations[]={
                    {190.,-199.,9.,10.}, {216.,-101.,12.,10.}, {191.,-71.,16.,13.}
                };
                for(const auto& Bank:Foundations)
                for(double A=-Bank.Depth;A<Bank.Depth;A+=1.35)
                for(double B=-Bank.Width;B<Bank.Width;B+=1.35)
                {
                    V P(Bank.North+A+Cuts.Range(-.56,.56),Bank.East+B+Cuts.Range(-.56,.56),0.);
                    V Up;
                    P.Z=FloorAt(P.X,P.Y,&Up);
                    if(!Firm(P,Up,.11) || Up.Z>Cuts.Range(.57,.91)) continue;
                    const double R=FMath::Min(Cuts.Range(.58,1.26),.64*Survey::RoadDistance(P.X,P.Y));
                    if(R<.34) continue;
                    const double Height=R*Cuts.Range(.49,.91);
                    Plate(P,Up,R,.91*R,Height,Cuts.Unit()<.54,true);
                }
                Flora Brae(32861),Split(6601);
                for(const auto& Bank:Banks)
                for(double A=-Bank.Depth;A<Bank.Depth;A+=2.)
                for(double B=-Bank.Width;B<Bank.Width;B+=2.)
                {
                    V P(Bank.North+A+Brae.Range(0.,2.),Bank.East+B+Brae.Range(0.,2.),0.);
                    const double Radius=FMath::Square(A/Bank.Depth)+FMath::Square(B/Bank.Width);
                    if(Radius>Brae.Range(.67,1.16)) continue;
                    // Where a bank meets a back wall, the coarse plot
                    // reserve still excludes ledges. Fit soft growth to
                    // the exact building and entrance footprints instead.
                    const bool Wild=Site.Clear(P,.51);
                    if(!Wild && !Yard(P,.51)) continue;
                    V Up;
                    P.Z=FloorAt(P.X,P.Y,&Up);
                    if(!Firm(P,Up,.43) || Up.Z>.976) continue;
                    const double Exposure=Noise(P.X,P.Y,12.)+.51*Noise(P.Y,P.X,4.2);
                    const double Dip=Fade(.958,.67,Up.Z);
                    if(Wild && Split.Unit()<(.035+.12*Dip)*(.93+.96*Exposure))
                        Shelves(Split,P,Up,true);
                    if(Up.Z<.59 || Exposure<Brae.Range(-.83,-.14)) continue;
                    const V Along=(Z^Up).GetSafeNormal(),Down=Up.GetSafeNormal2D();
                    const double Height=Brae.Range(.49,.97)*FMath::Clamp(1.-Exposure*.56,.65,1.29);
                    const int Count=Brae.Rng.RandRange(3,6);
                    for(int J=0;J<Count;++J)
                    {
                        const double T=2.*J/(Count-1)-1.;
                        V Q=P+Along*(T*1.86)+Down*Brae.Range(-.7,.7);
                        const double R=Height*(1.-.46*T*T)*Brae.Range(.72,1.41);
                        if(!Site.Clear(Q,R+.16) && !Yard(Q,R+.16)) continue;
                        V N;
                        Q.Z=FloorAt(Q.X,Q.Y,&N);
                        if(!Firm(Q,N,.59)) continue;
                        const auto Frame=FRotationMatrix::MakeFromZX(N,Along+Down*Brae.Range(-.64,.64));
                        const double Type=Brae.Unit();
                        if(Type<.16 && N.Z>.72)
                            Brae.Bush(AtRoot(Q,LowBrush[Patch(Q)]),Q,R,.74*R,.78*R,12);
                        else if(Type<.34 && N.Z>.66)
                            FrondFans.Emplace(Frame.ToQuat(),(Q-N*.036)*100.,V(R,R,.88*R));
                        else if(Type<.65)
                            Heather.Emplace(Frame.ToQuat(),(Q-N*.041)*100.,V(1.41*R,1.32*R,1.61*R));
                        else if(Seat(Q,Frame,.81*R,.34*R,.07*R))
                            Bent.Emplace(Frame.ToQuat(),Q*100.,V(1.16*R,R,1.32*R));
                    }
                }
            }

            // Overlapping tongues of fescue follow the contours. Shorten
            // them on convex ground where the ends would hang in the air.
            // A few taller clumps grow in the lee of each shoulder, thinning
            // to bracken where the pines take over.
            void Pasture()
            {
                Flora Erosion(64149);
                for(int I=-125;I<125;++I)
                for(int J=-125;J<125;++J)
                {
                    V P((I+Turf.Unit())*4.,(J+Turf.Unit())*4.,0.);
                    if(!Site.Clear(P,.85) || InGorge(P.X,P.Y)) continue;
                    V Up;
                    P.Z=FloorAt(P.X,P.Y,&Up);
                    if(!Firm(P,Up,.55)) continue;
                    const double Band=Noise(P.X-FlowAxis.X*P.Z,P.Y-FlowAxis.Y*P.Z,17.);
                    if(Up.Z<.83 && P.Z>14. && Erosion.Unit()<(.34+.49*Band)*Fade(.84,.64,Up.Z))
                        Shelves(Erosion,P,Up);
                    if(Up.Z<.67) continue;
                    const double Shade=Fade(.33,.93,Survey::Canopy(P));
                    const double Slope=Fade(.99,.83,Up.Z);
                    const double Cover=Noise(P.X,P.Y,27.)+.56*Noise(P.X,P.Y,8.)-.24*Up.X;
                    // The canopy closes over the floor gradually, leaving
                    // litter between islands of growth under the oldest trees.
                    if(Cover+.26*Slope-.48*Shade<Turf.Range(-.41,.16)) continue;
                    if(Survey::RoadDistance(P.X,P.Y)>27. && Turf.Unit()<.45+.25*Shade) continue;
                    const V Along=Up.Z<.986?(Z^Up).GetSafeNormal():Radial(.34+Noise(P.X,P.Y,46.));
                    const V Across=Z^Along;
                    const double Height=Turf.Range(.76,1.24)*FMath::Clamp(1.+.53*Cover,.64,1.4);
                    const int Count=Turf.Rng.RandRange(3,6);
                    for(int K=0;K<Count;++K)
                    {
                        const double T=2.*K/(Count-1)-1.;
                        V Q=P+Along*(2.71*T)+Across*Turf.Range(-.94,.94);
                        const double R=Turf.Range(1.02,1.73)*(1.-.44*T*T);
                        if(!Site.Clear(Q,1.22*R)) continue;
                        V Normal;
                        Q.Z=FloorAt(Q.X,Q.Y,&Normal);
                        if(!Firm(Q,Normal,.66)) continue;
                        const auto Frame=FRotationMatrix::MakeFromZX(Normal,
                            (Along+Across*Turf.Range(-.56,.56))*(K%2?-1.:1.));
                        const double H=Height*Turf.Range(.76,1.27)*(1.-.31*T*T);
                        const double Species=Turf.Unit();
                        if(Species<.22*Shade)
                            FrondFans.Emplace(Frame.ToQuat(),(Q-Normal*.03)*100.,V(.67*R,.67*R,.73*H));
                        else if(Species<.13+.21*Slope+.16*Shade)
                        {
                            if(Seat(Q,Frame,.74*R,.29*R,.069*H))
                                Bent.Emplace(Frame.ToQuat(),Q*100.,V(R,R,.83*H));
                        }
                        else
                        {
                            double Scale=R;
                            if(!Seat(Q,Frame,1.11*R,.58*R,.05*H))
                            {
                                Scale*=.56;
                                if(!Seat(Q,Frame,1.11*Scale,.58*Scale,.05*H)) continue;
                            }
                            Sward.Emplace(Frame.ToQuat(),Q*100.,V(Scale,Scale,H));
                        }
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
                Flora RearPlots(74013),Forecourt(86073);
                int Patches=0;
                for(const auto& Plot:Buildings)
                {
                    if(Plot.HalfDepth>5.3) continue;
                    const V Right=Z^Plot.Face;
                    for(V Out:{Right,-Right,-Plot.Face,Plot.Face})
                    {
                        const bool Front=(Out|Plot.Face)>.9;
                        const bool Gable=FMath::Abs(Out|Plot.Face)<.1;
                        const double Reach=Gable?Plot.HalfDepth:Plot.HalfWidth;
                        const V Wall=Plot.Origin+Out*(Gable?Plot.HalfWidth:Plot.HalfDepth);
                        // Only the crofts have a deep front setback. Leave the
                        // middle trampled right through to the door, and keep
                        // the tufts at the two corners beyond the last step.
                        if(Front && Survey::RoadDistance(Wall.X,Wall.Y)<3.46) continue;
                        Flora& Garden=Front?Forecourt:RearPlots;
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
                                const double Gap=Front?Garden.Range(2.29,3.47):
                                    (Wash?Garden.Range(.45,.92):Garden.Range(.91,Spread));
                                V P=Seed+Along*Garden.Range(-1.48,1.48)+Out*Gap;
                                if(Front && FMath::Abs((P-Wall)|Along)<.71*Reach) continue;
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
                const double Radius=FMath::Sqrt(RadiusSquared);
                const int First=Patch(P-V(Radius)),Last=Patch(P+V(Radius));
                for(int I=First/10;I<=Last/10;++I)
                for(int J=First%10;J<=Last%10;++J)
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
                        AtRoot(P,Obstacles).Rod(P-Up*.31,Head,.35*R,.17*R,Bark,TreeBark,8);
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
                    // Cover the two tapering halves of the fallen trunk.
                    // Leave the shattered end and scattered bark passable.
                    if(Survey::PortalMargin(P.X,P.Y)<=-2.2) for(double Sign:{-1.,1.})
                    {
                        const V Mid=P+Along*(Sign*.675*Scale)-Up*.106;
                        const V U=Along*(.69*Scale),W=Side*((.166-.018*Sign)*Width);
                        const V Cap=Up*(.106+(.235-.027*Sign)*Width);
                        const V A=Mid-U-W,B=Mid+U-W,C=Mid+U+W,D=Mid-U+W;
                        Obstacles.Quad(A,B,B+Cap,A+Cap,Bark);
                        Obstacles.Quad(C,D,D+Cap,C+Cap,Bark);
                        Obstacles.Quad(B,C,C+Cap,B+Cap,Bark);
                        Obstacles.Quad(D,A,A+Cap,D+Cap,Bark);
                        Obstacles.Quad(A+Cap,B+Cap,C+Cap,D+Cap,Bark);
                    }
                    // Reserve the whole downed length against the next log.
                    for(double T:{-1.21,.0,1.17})
                    {
                        const V Section=P+Along*(T*Scale);
                        Trunks[Patch(Section)].Add(Section);
                    }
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
                // Copy break directions before adding any key to the model map.
                TArray<FTransform> Breaks;
                if(const auto* Stumps=Kit.Models.Find(TEXT("ValeSnag")))
                for(const FTransform& Stump:*Stumps)
                {
                    const V Base=Stump.GetLocation()*.01;
                    Trunks[Patch(Base)].Add(Base);
                    if(Stump.GetScale3D().Z>.81) Breaks.Add(Stump);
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
                // On recent breaks a section of the upper stem still lies
                // along the axis of the tear. Its hollow butt points back
                // towards the stump. Older gaps have only the fungi left.
                const int OldLogs=Logs;
                for(const FTransform& Break:Breaks)
                {
                    const V Axis=Break.GetUnitAxis(EAxis::X).GetSafeNormal2D();
                    const double Scale=Break.GetScale3D().X;
                    const V P=Break.GetLocation()*.01+Axis*(1.88*Scale+1.06);
                    Settle(P,Axis,Scale);
                }
                UE_LOG(LogTemp,Display,TEXT("VALE_DECAY %d fallen pines, %d beside stumps"),Logs,Logs-OldLogs);
            }

            // Stones washed out of a bare shoulder collect against the
            // rough grass. Keep the grit low, even where it meets the path.
            void WashedGravel(Flora& Bank,V Edge,V Out,double Depth)
            {
                V P=Edge+Out*Bank.Range(-.29,.24);
                V Up;
                P.Z=FloorAt(P.X,P.Y,&Up);
                const double Width=Bank.Range(.32,.54)*Depth;
                const double Length=Bank.Range(.65,1.31);
                if(!Site.Clear(P,-.33) || !Firm(P,Up,.9)) return;
                const auto Frame=FRotationMatrix::MakeFromZX(Up,Out+(Z^Out)*Bank.Range(-.12,.12));
                if(!Seat(P,Frame,.65*Width,.95*Length,.016)) return;
                Kit.Slope(TEXT("ValeGravel"),P-Up*.005,Frame.Rotator(),
                          V(Width,Length,Bank.Range(.44,.91)));
            }

            void WaysideFlowers()
            {
                // Seed colonies rather than an evenly spaced band of flowers.
                // Foxgloves favour breaks in the trees. On open hill grazings
                // the low whin spreads along stony contours above the track.
                Flora Seed(13591);
                int Bells=0,Gorse=0;
                auto Colony=[&](V P,V Along,bool Purple)
                {
                    const V Side=Z^Along;
                    const int Count=Seed.Rng.RandRange(3,Purple?8:6);
                    const double Tall=Seed.Range(.82,1.22);
                    for(int J=0;J<Count;++J)
                    {
                        const double T=2.*J/(Count-1.)-1.;
                        const double Size=Tall*(1.-.42*T*T)*Seed.Range(.68,1.22);
                        V Q=P+Along*(T*(Purple?1.34:2.91))+Side*Seed.Range(-.67,.67);
                        if(!Site.Clear(Q,Purple?.34:Size+.21) || NearTrunk(Q,Purple?.34:1.25)) continue;
                        V Up;
                        Q.Z=FloorAt(Q.X,Q.Y,&Up);
                        if(!Firm(Q,Up,Purple?.83:.66)) continue;
                        const auto Frame=FRotationMatrix::MakeFromZX(Up+Z*(Purple?2.4:.33),Radial(Seed.Unit()*Circle));
                        const double Span=Size*Seed.Range(.73,1.09);
                        if(!Seat(Q,Frame,(Purple?.24:.53)*Span,(Purple?.23:.49)*Span,(Purple?.046:.128)*Size)) continue;
                        Kit.Slope(Purple?TEXT("ValeFoxglove"):TEXT("ValeWhin"),Q-Up*(Purple?.029:.053),
                                  Frame.Rotator(),V(Span,Span,Size*(Purple?1.02:.87)));
                        if(Purple) ++Bells; else ++Gorse;
                    }
                };
                for(const auto& Road:Survey::Streets())
                {
                    if(Road.Type!=Survey::Cart && Road.Type!=Survey::Trail) continue;
                    const V Along=(Road.B-Road.A).GetSafeNormal2D();
                    const double Length=V::Dist2D(Road.A,Road.B);
                    for(double T=Seed.Range(1.,11.);T<Length;T+=Seed.Range(8.,21.))
                    {
                        const V Out=(Z^Along)*(Seed.Unit()<.5?1.:-1.);
                        const V P=Road.A+Along*T+Out*(Road.Half+Seed.Range(.91,3.17));
                        const double Shade=Survey::Canopy(P);
                        if(Shade>.83 || OpenView(P)) continue;
                        const double Lee=Noise(P.X,P.Y,38.)+.47*Noise(P.X,P.Y,8.);
                        if(Shade<.39 && Lee<-.08)
                            Colony(P+Out*Seed.Range(.64,2.66),Along,false);
                        else if(Lee+.66*Shade>.19)
                            Colony(P,Along,true);
                    }
                }
                // Let the same low crowns break the bare ridgelines behind
                // the fields without screening the farm doors or the burgh.
                for(int I=0;I<2400;++I)
                {
                    V P(Seed.Range(-469.,452.),Seed.Range(-455.,461.),0.);
                    if(OpenView(P) || !Site.Clear(P,4.) || Survey::Canopy(P)>.32) continue;
                    V Up;
                    P.Z=FloorAt(P.X,P.Y,&Up);
                    if(Up.Z<.71 || Up.Z>.968 || Noise(P.X,P.Y,42.)>-.11) continue;
                    Colony(P,(Z^Up).GetSafeNormal(),false);
                }
                UE_LOG(LogTemp,Display,TEXT("VALE_VERGES %d foxgloves, %d whin"),Bells,Gorse);
            }

            void Underwood()
            {
                Pasture();
                Braes();
                Floodplain();
                Windfall();
                FallenPines();
                Backyards();
                WaysideFlowers();
                // Let bare earth cut into the turf in runs several metres
                // long. The ragged inner strip gives way to taller grass and
                // sheltered bracken on the bank behind each break.
                Flora Bank(37741);
                for(const auto& S:Survey::Streets())
                {
                    if(S.Type!=Survey::Cart && S.Type!=Survey::Trail &&
                       !(S.Type==Survey::Ledge && S.A.Y>121.)) continue;
                    const V Along=(S.B-S.A).GetSafeNormal2D(),Side=Z^Along;
                    const double Length=(S.B-S.A).Size2D();
                    for(double Hand:{-1.,1.})
                    for(double T=Winds.Unit();T<Length;T+=Winds.Range(.73,1.44))
                    {
                        const V Out=Side*Hand;
                        const V P=S.A+Along*T+Out*S.Half;
                        const double Growth=Noise(P.X,P.Y,11.);
                        const double Wear=Fade(-.27,.41,Noise(P.X,P.Y,4.6)-Growth*.51);
                        const bool Shade=Survey::Canopy(P)>.44;
                        const V Face=Along*Hand+Side*Winds.Range(-.56,.56);
                        if(!Survey::HasPaving(S) && Bank.Unit()<.11+.56*Wear)
                            WashedGravel(Bank,P,Out,.73+.74*Wear);
                        if(Growth>-.33 || Winds.Unit()<.48)
                        {
                            const double Reach=Winds.Range(.21,.57)+Wear*Wear*.95;
                            Stand(P+Out*Reach,Face,Winds.Range(.59,1.14)*(1.-.35*Wear),false);
                        }
                        if(Growth>-.16)
                        {
                            Stand(P+Out*Winds.Range(.93,1.71),-Face,Winds.Range(.95,1.56),Shade);
                            if(Winds.Unit()<.51)
                                Stand(P+Out*Winds.Range(1.9,4.4),Side,Winds.Range(.98,1.76),Shade);
                        }
                        if(!Shade || Winds.Unit()>.43) continue;
                        V Toe=P-Out*Winds.Range(.14,1.12);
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
                    if(!Firm(P,Up,.74)) continue;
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
                // Keep hand-placed growth around masonry. Append the smaller
                // existing list to the field batch before transferring ownership.
                auto Merge=[&](FName Name,TArray<FTransform>& Stands)
                {
                    auto& Local=Kit.Models.FindOrAdd(Name);
                    Stands.Append(MoveTemp(Local));
                    Local=MoveTemp(Stands);
                };
                Merge(TEXT("ValeSward"),Sward);
                Merge(TEXT("ValeBent"),Bent);
                Merge(TEXT("ValeBracken"),FrondFans);
                Merge(TEXT("ValeHeather"),Heather);
                Merge(TEXT("ValeDuff"),Duff);
                Merge(TEXT("ValeRoots"),Roots);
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
                // Capacity hints from VALE_UNDERWOOD for the two largest instance batches.
                Sward.Reserve(110000);
                Bent.Reserve(56000);
                Grove(false);
                Grove(true);
                // The field structures occupy open moor. Mark their footprints
                // after the fir survey to keep the same seeded forest elsewhere.
                auto ReserveField=[&](const TCHAR* Name,double Back,double Depth,double Width)
                {
                    if(const auto* Items=Kit.Models.Find(FName(Name)))
                    for(const auto& Item:*Items)
                    {
                        const V Face=Item.GetUnitAxis(EAxis::X);
                        const double Scale=Item.GetScale3D().X;
                        Site.Reserve(Item.GetLocation()*.01-Face*(Back*Scale),Face,
                                     Depth*Scale+1.25,Width*Scale+1.25,2);
                    }
                };
                ReserveField(TEXT("ValeBellGable"),1.8,3.37,3.73);
                ReserveField(TEXT("ValeLintKiln"),1.04,2.18,2.62);
                ReserveField(TEXT("ValeFieldGate"),0.,.42,2.13);
                ReserveField(TEXT("ValeHurdle"),0.,.14,1.21);
                ReserveField(TEXT("ValeMarch"),0.,1.03,1.03);
                Moor();
                Fields(Owner,Surface);
                Verges();
                Gardens(Owner,Surface);
                Scree();
                Escarpments();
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
