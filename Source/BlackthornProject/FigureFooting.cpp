#include "FigureFooting.h"
#include "FigureSteps.h"
#include "Masonry.h"
#include "Engine/SkeletalMesh.h"

namespace
{
    constexpr double Ankle=.125;
    const FVector FootingUp(0.,0.,1.);
    double Unit(double T) {return FMath::Clamp(T,0.,1.);}
    double Ease(double T) {T=Unit(T);return T*T*(3.-2.*T);}
    double Sine(double T) {return FMath::Sin(UE_DOUBLE_PI*Unit(T));}
    FQuat Facing(FVector V) {return V.GetSafeNormal2D().Rotation().Quaternion();}
    FQuat Turn(double Radians) {return FQuat(FootingUp,Radians);}
    FQuat Pitch(double Radians) {return FQuat(FVector::RightVector,Radians);}
    FTransform Mix(const FTransform& A,const FTransform& B,double T)
    {
        FTransform Out;
        Out.Blend(A,B,Unit(T));
        return Out;
    }

    // Take rotations along with the step, including during a reversal.
    // FTransform composition here is local * parent.
    FTransform Metres(FTransform T)
    {
        T.ScaleTranslation(.01);
        return T;
    }
}

// Restrict the extended Market road to a few panels per sole sample.
static FIntPoint StreetCell(FVector P)
{
    return FIntPoint(FMath::FloorToInt(P.X/8.),FMath::FloorToInt(P.Y/8.));
}

bool FWyndSurface::Read(const TMap<FName,TArray<FTransform>>& Models,FVector Home,
                        const UFigurePaving* Approach,const Masonry::Batch* PavingMesh)
{
    RoadBed=Approach;
    const FBox Corridor=FBox(Home,Home).ExpandBy(24.)+Survey::MarketSpawn()/Survey::WorldScale;
    const FBox Bounds=Corridor.ExpandBy(18.);
    auto AddToCells=[this](FVector Low,FVector High,auto Add)
    {
        const FIntPoint A=StreetCell(Low),B=StreetCell(High);
        for(int X=A.X;X<=B.X;++X)
            for(int Y=A.Y;Y<=B.Y;++Y) Add(Cells.FindOrAdd(FIntPoint(X,Y)));
    };
    if(RoadBed && PavingMesh)
    {
        // StoneFan in Staircase.cpp fills the turns between tiled streets.
        const auto& Mesh=*PavingMesh;
        for(int32 I=0;I<Mesh.Indices.Num();I+=3)
        {
            const int32 J=Mesh.Indices[I];
            if(Mesh.UV[J]!=FVector2D(Masonry::Ground,2.)) continue;
            const FVector A=Mesh.Pos[J]/Survey::WorldScale;
            if(!Bounds.IsInside(A)) continue;
            const FVector B=Mesh.Pos[Mesh.Indices[I+1]]/Survey::WorldScale;
            const FVector C=Mesh.Pos[Mesh.Indices[I+2]]/Survey::WorldScale;
            const double Area=((B-A)^(C-A)).Z;
            if(FMath::Abs(Area)<.01) continue;
            AddToCells(A.ComponentMin(B).ComponentMin(C),A.ComponentMax(B).ComponentMax(C),
                [&](FCell& Cell){Cell.Corners.Add({A,B-A,C-A,Area});});
        }
    }
    Bed=LoadObject<UFigurePaving>(nullptr,TEXT("/Game/Figures/WyndFooting.WyndFooting"));
    if(!Bed || Bed->Heights.Num()!=3*Bed->Rows*Bed->Columns) return false;
    double Best=15.;
    bool HaveRoadPanels=false;
    int32 Pattern=0;
    for(FName Name:{FName(TEXT("ValePaveA")),FName(TEXT("ValePaveB")),FName(TEXT("ValeWyndSteps")),
                    FName(TEXT("ValeTreadA")),FName(TEXT("ValeTreadB"))})
    {
        if(Pattern>=3 && !RoadBed) break;
        if(RoadBed && Pattern==2) {++Pattern;continue;}
        if(const auto* Tiles=Models.Find(Name))
        for(const FTransform& Tile:*Tiles)
        {
            const FTransform T=Metres(Tile);
            const FVector Offset=T.GetLocation()-Home;
            if(RoadBed)
            {
                const FVector P=T.GetLocation();
                if(!Bounds.IsInside(P) || (Pattern>=3 && T.GetScale3D().Y<1.35)) continue;
                HaveRoadPanels=true;
                const FVector Extent(Pattern==2?6.:5.);
                AddToCells(P-Extent,P+Extent,[&](FCell& Cell){Cell.Panels.Add({T,Pattern});});
            }
            else
            {
                if(Offset.Size2D()>21. || FMath::Abs(Offset.Z)>5.) continue;
                Patches.Add({T,Pattern});
            }
            if(Pattern==2 && Offset.Size2D()<Best && (Offset|T.GetRotation().GetForwardVector())>0.)
            {
                Best=Offset.Size2D();
                Stair=T;
                Run=T.GetScale3D().X*4./7.;
                Rise=T.GetScale3D().Z*.16;
            }
        }
        ++Pattern;
    }
    // The residential road uses individual treads and ends before High Wynd.
    return RoadBed?HaveRoadPanels:Run>.39 && Run<.8 && Rise>.08 && Rise<.24;
}

double FWyndSurface::Height(FVector Point) const
{
    if(RoadBed && Point.Y>=Survey::StartEast+RoadBed->BridgeStart && FMath::Abs(Point.X-Survey::StartNorth)<1.98)
        return RoadBed->BridgeHeight(Point);
    const FCell* Cell=RoadBed?Cells.Find(StreetCell(Point)):nullptr;
    double Highest=-1.e5;
    for(const FPatch& Tile:Cell?Cell->Panels:Patches)
    {
        const FTransform& T=Tile.Placement;
        const bool Flight=Tile.Pattern==2;
        const FVector& N=Tile.Normal;
        // Intersect the vertical line with this instance's reference plane
        // before addressing the grid. Adjacent paving panels reverse pitch.
        FVector Probe=Point;
        Probe.Z+=((T.GetLocation()-Point)|N)/N.Z;
        FVector Local=T.InverseTransformPosition(Probe);
        const bool Tread=Tile.Pattern>=3;
        const int32 Width=Tread?Bed->TreadWidth:Bed->Columns,Rows=Tread?Bed->TreadRows:Bed->Rows;
        const double X=(Local.X+(Flight?0.:Tread?.20:2.))/Bed->Spacing;
        const double Y=(Local.Y+(Tread?1.98:3.25))/Bed->Spacing;
        if(X<-.51 || Y<-.51 || X>Width-.49 || Y>Rows-.49) continue;
        const int32 I=FMath::Clamp(FMath::RoundToInt(X),0,Width-1);
        const int32 J=FMath::Clamp(FMath::RoundToInt(Y),0,Rows-1);
        const int16 H=Tread?RoadBed->Heights[Bed->BridgeSamples+((Tile.Pattern-3)*Rows+J)*Width+I]:
                            Bed->Heights[(Tile.Pattern*Rows+J)*Width+I];
        if(H==MIN_int16) continue;
        Local.Z=H*.001;
        const double Z=T.TransformPosition(Local).Z;
        if(FMath::Abs(Z-Point.Z)<.32) Highest=FMath::Max(Highest,Z);
    }
    if(Cell && Highest< -1.e4)
    for(const auto& T:Cell->Corners)
    {
        const FVector D=Point-T.A;
        const double U=(D^T.V).Z/T.Area,V=(T.U^D).Z/T.Area;
        const double Z=T.A.Z+U*T.U.Z+V*T.V.Z;
        if(U>=-.001 && V>=-.001 && U+V<=1.001 && FMath::Abs(Z-Point.Z)<.36)
            Highest=FMath::Max(Highest,Z);
    }
    // On a narrow joint between panels retain the survey height.
    return Highest< -1.e4?Point.Z:Highest;
}

FTransform FWyndSurface::Sole(FVector Point,FVector Forward) const
{
    // Six samples under the heel, arch and forefoot. Fit a plane to the
    // high spots. A recessed mortar joint mustn't turn the whole boot.
    const FVector Right=FootingUp^Forward;
    double H[3][2];
    double Top=Point.Z-.3;
    for(int J=0;J<3;++J)
    for(int K=0;K<2;++K)
    {
        H[J][K]=Height(Point+Forward*(.119*J-.05)+Right*(K?.044:-.044));
        Top=FMath::Max(Top,H[J][K]);
    }
    double Slope=0.,Cross=0.;
    for(int J=0;J<3;++J)
    {
        for(double& Z:H[J]) Z=FMath::Max(Top-.027,Z);
        Cross+=H[J][1]-H[J][0];
        Slope+=(H[J][1]+H[J][0])*(J-1);
    }
    Slope=FMath::Clamp(Slope/.476,-.09,.09);
    Cross=FMath::Clamp(Cross/.264,-.08,.08);
    const FVector Normal=(FootingUp-Forward*Slope-Right*Cross).GetSafeNormal();
    Point.Z=Top-.05;
    for(int J=0;J<3;++J)
    for(int K=0;K<2;++K)
        Point.Z=FMath::Max(Point.Z,H[J][K]-Slope*(.119*J-.05)-Cross*(K?.044:-.044));
    // A high sett under the centreline or the tip may have been missed
    // by the side samples. Account for the slight upsweep at the toe.
    const double Nominal=Point.Z;
    for(double X:{-.073,.05,.152,.16,.247})
    {
        FVector Under=Point+Forward*X;
        Under.Z=Nominal;
        const double Extra=X>.22?.004:0.;
        const double Support=Height(Under)-Slope*X-Extra;
        if(Support<Nominal+.042) Point.Z=FMath::Max(Point.Z,Support);
    }
    return FTransform(FRotationMatrix::MakeFromZX(Normal,Forward).ToQuat(),Point);
}

void FWyndWalk::ReadPose(const UFigureSteps& Clip,double Frame,TArrayView<FTransform> Out) const
{
    Frame=FMath::Clamp(Frame,0.,Clip.WalkFrames-1.0);
    const int32 A=FMath::FloorToInt(Frame), Base=(A+Clip.IdleFrames)*Out.Num();
    const int32 Next=A+1==Clip.WalkFrames?Base:Base+Out.Num();
    for(int32 I=0;I<Out.Num();++I)
        Out[I]=Mix(Clip.Samples[Base+I],Clip.Samples[Next+I],Frame-A);
    Out[0].SetLocation(Home+Down.RotateVector(Out[0].GetLocation()*.01));
    Out[0].SetRotation(Down*Out[0].GetRotation());
}

FTransform FWyndWalk::Foot(TArrayView<FTransform> Out,int32 Side) const
{
    const FLeg& L=Legs[Side];
    return Metres(Out[L.Ankle]*Out[L.Knee]*Out[L.Hip]*Out[Pelvis])*Out[0];
}

bool FWyndWalk::Bind(const UFigureSteps& Clip,int32 Lane)
{
    // Mid-stance samples on the four original takes. The new route picks up
    // the returning right foot and loops a measured R-L-R upper-body stride.
    struct FTiming {int32 Join,First,Other,Last; double Seconds,Length;};
    constexpr FTiming Takes[]={{209,78,95,112,.545,.613},{277,122,143,163,.700,.545},
                               {258,120,138,155,.593,.535},{278,82,101,120,.634,.507}};
    const auto& Take=Takes[Lane];
    Join=Take.Join; First=Take.First; Other=Take.Other; Last=Take.Last;
    Pace=Take.Seconds;
    StepLength=Take.Length;
    Knight=Lane==0;
    Mage=Lane==1;
    const auto& Ref=Clip.Body->GetRefSkeleton();
    const int32 Num=Ref.GetNum();
    if(Clip.WalkFrames<=Join+24 || (Clip.IdleFrames+Clip.WalkFrames+Clip.Carvings)*Num!=Clip.Samples.Num()) return false;
    auto Bone=[&](const TCHAR* Name){return Ref.FindBoneIndex(FName(Name));};
    Pelvis=Bone(TEXT("Pelvis")); Spine=Bone(TEXT("Spine")); Chest=Bone(TEXT("Chest"));
    Head=Bone(TEXT("Head")); Train=Bone(TEXT("Train"));
    if(Pelvis<0 || Spine<0 || Chest<0 || Head<0 || (Mage && Train<0)) return false;
    const TArray<FTransform>& Rest=Ref.GetRefBonePose();
    for(int S=0;S<2;++S)
    {
        auto Limb=[&](const TCHAR* Part){return Ref.FindBoneIndex(FName(*(FString(Part)+(S?TEXT(".R"):TEXT(".L")))));};
        FLeg& L=Legs[S];
        L.Hip=Limb(TEXT("Thigh")); L.Knee=Limb(TEXT("Shin")); L.Ankle=Limb(TEXT("Foot"));
        L.Toe=Limb(TEXT("Toe")); L.Hem=Limb(TEXT("Hem"));
        if(L.Hip<0 || L.Knee<0 || L.Ankle<0 || L.Hem<0 || (!Mage && L.Toe<0)) return false;
        L.Thigh=Rest[L.Knee].GetLocation().Size()*.01;
        L.Calf=Rest[L.Ankle].GetLocation().Size()*.01;
    }

    return true;
}

bool FWyndWalk::PlanFord(const UFigureSteps& Clip)
{
    if(!Bind(Clip,1) || !Clip.IdleFrames) return false;
    Ford=true;
    Home=FVector::ZeroVector;
    Down=FQuat::Identity;
    // Work along the shingle on the west bank. Sample the curve by
    // distance so the walker doesn't accelerate through the narrow ends.
    auto Bank=[](double A)
    {
        const double X=Survey::FordNorth+6.6*FMath::Sin(A);
        const double Edge=Survey::Channel(X)-Survey::Radius(X);
        return FVector(X,Edge-4.54+2.12*FMath::Cos(A)+.44*FMath::Sin(3.*A),0.);
    };
    constexpr int Samples=240;
    TArray<double> Arc;
    Arc.Reserve(Samples+1);
    Arc.Add(0.);
    FVector Previous=Bank(0.);
    for(int I=1;I<=Samples;++I)
    {
        constexpr double Step=2.*UE_DOUBLE_PI/Samples;
        const FVector Here=Bank(I*Step);
        Arc.Add(Arc.Last()+FVector::Dist2D(Here,Previous));
        Previous=Here;
    }
    const int Count=2*FMath::RoundToInt(Arc.Last()/.90);
    const double Stride=Arc.Last()/Count;
    auto Centre=[&](int I)
    {
        const double Distance=((I+Count)%Count)*Stride;
        int J=1;
        while(J<Samples && Arc[J]<Distance) ++J;
        const double U=(Distance-Arc[J-1])/(Arc[J]-Arc[J-1]);
        return Bank(2.*UE_DOUBLE_PI*(J-1+U)/Samples);
    };
    // Keep one previous plant and two following ones across the seam.
    // Vary the cadence gently while each supporting sole remains fixed.
    double At=0.,Dry=100.;
    for(int I=-1;I<Count+2;++I)
    {
        FVector P=Centre(I);
        const FQuat Heading=Facing(Centre(I+1)-Centre(I-1));
        FVector Shoe=P+Heading.GetRightVector()*(Support(I+1)?.084:-.084);
        FVector Normal;
        Shoe.Z=Masonry::Understory::FloorAt(Shoe.X,Shoe.Y,&Normal)+.009;
        Dry=FMath::Min(Dry,Shoe.Z-Survey::Water(Shoe.X));
        P.Z=Masonry::Understory::FloorAt(P.X,P.Y)+.009;
        const FQuat Slope=FRotationMatrix::MakeFromZX(Normal,Heading.GetForwardVector()).ToQuat();
        Steps.Add({FTransform(Slope,Shoe),P,Heading,I<0?-1.:At,-1});
        if(I==Count) Duration=At;
        if(I>=0) At+=.94+.14*FMath::Sin(4.*UE_DOUBLE_PI*I/Count)+.07*FMath::Cos(10.*UE_DOUBLE_PI*I/Count);
    }
    SmoothPath(Clip,[](FVector P){return Masonry::Understory::FloorAt(P.X,P.Y)+.015;});
    UE_LOG(LogTemp,Display,TEXT("FORD_MAGE steps=%d speed=%.2f m/s dry=%.3f m start=%s"),
        Count,Arc.Last()/Duration,Dry,*Steps[1].Centre.ToString());
    if(FParse::Param(FCommandLine::Get(),TEXT("ValeAudit"))) Inspect(Clip,FWyndSurface{});
    return true;
}

bool FWyndWalk::Plan(const UFigureSteps& Clip,const FWyndSurface& Ground,FVector Origin,int32 Lane)
{
    if(!Bind(Clip,Lane)) return false;
    Home=Origin;
    const FVector Ahead=Ground.Stair.GetRotation().GetForwardVector();
    const FVector Right=FootingUp^Ahead;
    Down=Facing(-Ahead);
    TArray<FTransform> Out;
    Out.SetNum(Clip.Body->GetRefSkeleton().GetNum());
    const FVector Base=Ground.Stair.GetLocation();
    const double Run=Ground.Run;
    // Evaluate the opening performance against the actual cobbles. Ground
    // queries are made only as the static street is built.
    Approach.Reserve(Join+23);
    for(int I=0;I<=Join+22;++I)
    {
        ReadPose(Clip,I,Out);
        auto& A=Approach.AddDefaulted_GetRef();
        for(int S=0;S<2;++S)
        {
            const auto Shoe=Foot(Out,S);
            FVector At=Shoe.GetLocation();
            At.Z=Home.Z;
            const FQuat Heading=Facing(Shoe.GetRotation().GetForwardVector());
            auto Flat=Ground.Sole(At,Heading.GetForwardVector());
            Flat.SetRotation(Flat.GetRotation()*Heading.Inverse());
            A.Floor[S]=Flat;
        }
    }
    // The last two measured footprints supply position and velocity on
    // entry. Keep the lanes between the gutters across the entire flight.
    for(int I=0;I<2;++I)
    {
        const int K=I?Join:Join-FMath::RoundToInt(Pace*30.);
        ReadPose(Clip,K,Out);
        const auto Shoe=Foot(Out,I);
        const FQuat Heading=Facing(Shoe.GetRotation().GetForwardVector());
        auto Sole=Approach[K].Floor[I];
        Sole.SetRotation(Sole.GetRotation()*Heading);
        FVector Mid=Out[0].GetLocation();
        Mid.Z=Sole.GetLocation().Z;
        Steps.Add({Sole,Mid,Out[0].GetRotation(),K/30.,-1});
    }
    const FVector From=Steps.Last().Centre;
    const FVector StairBase=Base+Right*((Lane-1.5)*1.025);
    auto Place=[&](FVector Point,FQuat FacingDir,int32 Tread,double Period,double Width=.102)
    {
        const double Sign=Support(Steps.Num())?1.:-1.;
        const FVector Offset=FacingDir.GetRightVector()*(Sign*Width);
        FTransform Sole=Ground.Sole(Point+Offset,FacingDir.GetForwardVector());
        Point.Z=Sole.GetLocation().Z;
        Steps.Add({Sole,Point,FacingDir,Steps.Last().At+Period,Tread});
    };
    auto Road=[&](FVector A,FVector B)
    {
        const int N=FMath::Max(3,FMath::RoundToInt(FVector::Dist2D(A,B)/StepLength));
        for(int I=1;I<=N;++I)
        {
            const double T=double(I)/N;
            const double Blend=Ease(T);
            const double Sideways=(B-A)|Right;
            FVector P=FMath::Lerp(A,B,T)+Right*(Sideways*(Blend-T));
            const FVector Travel=(B-A)+Right*(Sideways*(6.*T*(1.-T)-1.));
            Place(P,Facing(Travel),-1,Pace,.099);
        }
    };
    const FQuat Uphill=Facing(Ahead);
    const double Period=Pace*(Mage?1.08:1.125);
    const int32 Crest=6;
    // Position the ball over the centre, with room for the toe at the
    // uphill lip. Each seven-course module has its own measured scale.
    auto Course=[&](int I)
    {
        return StairBase+Ahead*((I+.452)*Run)+FootingUp*((I+.84)*Ground.Rise);
    };
    Road(From,StairBase-Ahead*(Run*.55+.081));
    Enter=Steps.Last().At;
    for(int I=0;I<=Crest;++I) Place(Course(I)-Ahead*.081,Uphill,I,Period);
    const double Sign=Support(Steps.Num())?1.:-1.;
    for(double Fraction:{.22,.49,.77,1.})
    {
        const FQuat Heading=Turn(Sign*Fraction*UE_DOUBLE_PI)*Uphill;
        Place(Course(Crest)-Heading.GetForwardVector()*.081,Heading,Crest,Period*.77,.116);
    }
    for(int I=Crest-1;I>=0;--I) Place(Course(I)+Ahead*.081,Down,I,Period);
    const FVector Bottom=StairBase-Ahead*(Run*.55-.081);
    Place(Bottom,Down,-1,Period);
    Leave=Steps.Last().At;
    Road(Bottom,Home);
    // Reunite the feet at their exact bind positions for an invisible
    // handoff to the breathing loop. The two feet are staggered in plate.
    const double Finish=Steps.Last().At;
    for(int J=0;J<2;++J)
    {
        const int S=Support(Steps.Num()-1+J);
        FTransform Sole=Approach[0].Floor[S];
        Sole.SetRotation(Sole.GetRotation()*Down);
        FVector Mid=Home;
        Mid.Z=Sole.GetLocation().Z;
        if(!J) Steps.Last()={Sole,Mid,Down,Finish,-1};
        else Steps.Add({Sole,Mid,Down,Finish+Pace,-1});
    }
    Duration=Steps.Last().At+1.4;
    SmoothPath(Clip,[&Ground](FVector P){return Ground.Height(P);});
    return true;
}

void FWyndWalk::SmoothPath(const UFigureSteps& Clip,TFunctionRef<double(FVector)> Height)
{
    const auto& Rest=Clip.Body->GetRefSkeleton().GetRefBonePose();
    TArray<FTransform> Out;
    Out.SetNum(Rest.Num());
    // Look ahead over the static route once. Limit hip speed before a
    // drop, then round the envelope while keeping both feet reachable.
    const int32 Count=FMath::CeilToInt(Duration*60.);
    TArray<double> Limit;
    Limit.Reserve(Count);
    for(int J=0;J<Count;++J)
    {
        Evaluate(Clip,J*Duration/Count,Out);
        Limit.Add((Out[0].GetLocation().Z+Out[Pelvis].GetLocation().Z)*.01);
    }
    const double MaxChange=(Ford?.18:.84)*Duration/Count;
    for(int J=1;J<Count;++J) Limit[J]=FMath::Min(Limit[J],Limit[J-1]+MaxChange);
    for(int J=Count-2;J>=0;--J) Limit[J]=FMath::Min(Limit[J],Limit[J+1]+MaxChange);
    Heights.SetNum(Count);
    // A centred kernel has no timing lag relative to the foot contacts.
    for(int J=0;J<Count;++J)
    {
        double Sum=0.;
        for(int D=-8;D<=8;++D)
            Sum+=Limit[(J+D+Count)%Count]*(9-FMath::Abs(D));
        Heights[J]=Sum/81.;
    }
    // Reuse the envelope storage for the excess above it.
    for(int J=0;J<Count;++J) Limit[J]=FMath::Max(0.,Heights[J]-Limit[J]);
    for(int J=0;J<Count;++J)
    {
        double Lower=0.;
        for(int D=-10;D<=10;++D)
            Lower=FMath::Max(Lower,Limit[(J+D+Count)%Count]*Ease(1.-FMath::Abs(D)*.09));
        Heights[J]-=Lower;
    }
    if(Mage)
    {
        // The train extends 80 cm behind the ankles. Sample the bottom
        // edge of the sculpt after applying its actual animated transform.
        // A single centre probe misses the lip halfway along a fold.
        const FVector Pivot=Rest[Train].GetLocation()*.01+Rest[Pelvis].GetLocation()*.01;
        TArray<double> Lift;
        Lift.Reserve(Count);
        for(int J=0;J<Count;++J)
        {
            const double Time=J*Duration/Count;
            Evaluate(Clip,Time,Out);
            const FTransform Tail=Metres(Out[Train]*Out[Pelvis]*Out[0]);
            double Raise=0.;
            for(double X:{-.245,-.32,-.465,-.56,-.655,-.72,-.80})
            for(double Side:{-1.,0.,1.})
            {
                const double Width=X<-.67?.118:.243;
                const FVector P=Tail.TransformPosition(FVector(X,Side*Width,X<-.5?-.03:-.019)-Pivot);
                Raise=FMath::Max(Raise,Height(P)-P.Z);
            }
            Lift.Add(FMath::Min(.185,Raise));
        }
        TrainLift.SetNumZeroed(Count);
        for(int J=0;J<Count;++J)
        for(int D=-15;D<=15;++D)
            TrainLift[J]=FMath::Max(TrainLift[J],Lift[(J+D+Count)%Count]*Ease(1.-FMath::Abs(D)/16.));
    }
}

FTransform FWyndWalk::Swing(int32 I,double Phase,double& Flex) const
{
    // Phase zero is mid-stance. Phase one passes the other ankle, phase
    // two is the next mid-stance of this foot. Include double support.
    const FTransform& A=Steps[I].Sole;
    const FTransform& B=Steps[FMath::Min(I+2,Steps.Num()-1)].Sole;
    const bool End=I+2>=Steps.Num();
    const double Delta=B.GetLocation().Z-A.GetLocation().Z;
    const double UpStep=End?0.:Ease((Delta-.035)/.11);
    const double DownStep=End?0.:Ease((-Delta-.035)/.11);
    const double U=Unit((Phase-.56)/.88);
    const double Flight=Sine(U);
    const double Length=End?0.:FVector::Dist2D(A.GetLocation(),B.GetLocation());
    const double Effort=End?0.:FMath::Clamp(Length/1.12,.32,1.);
    // Going up, clear the first nosing before advancing. Going down,
    // carry the heel out over the lip before letting the leg extend.
    const double T=Ease((U-.12*UpStep)/(1.-.12*UpStep-.085*DownStep));
    const double Rise=Ease((U-.32*DownStep)/(1.-.32*DownStep-.33*UpStep));
    const double Arc=Flight*Flight;
    const FQuat Heading=FQuat::Slerp(A.GetRotation(),B.GetRotation(),Ease(U));
    FVector P=FMath::Lerp(A.GetLocation(),B.GetLocation(),T);
    P.Z=A.GetLocation().Z+Delta*Rise+(.044+.053*UpStep+.035*DownStep)*Arc;
    // The back edge is still over the previous tread late in a
    // descending swing. Keep it above the lip until it can settle.
    P.Z+=.018*DownStep*Ease((U-.45)/.24)*(1.-Ease((U-.76)/.24));
    P+=Heading.GetRightVector()*((Support(I)?1.:-1.)*Arc*(.029+.04*(1.-Effort)));
    const double Push=Ease((Phase-.21)/.45)*(1.-Ease((U-.11)/.61));
    const double Heel=Ease((U-.56)/.40)*(1.-Ease((Phase-1.44)/.22));
    const double Angle=Effort*((.645+.065*UpStep)*Push-(.21-.14*DownStep)*Heel);
    Flex=FMath::Max(0.,Angle)*(1.-Ease((U-.025)/.57));
    const double Ball=Knight?.152:.16;
    const double HeelEdge=Knight?.077:.105;
    const FVector Pivot(Angle>=0.?Ball:-HeelEdge,0,0);
    const FQuat Roll=Pitch(Angle);
    FVector Offset=Pivot+Roll.RotateVector(FootingUp*Ankle-Pivot);
    Offset.Z+=.098*FMath::Sin(FMath::Max(0.,Angle-(Mage?0.:Flex)));
    P+=Heading.RotateVector(Offset);
    return FTransform(Heading*Roll,P);
}

void FWyndWalk::Solve(TArrayView<FTransform> Out,const FTransform* Feet,double Weight,double Ceiling) const
{
    // Work in component metres. The root carries the course height,
    // leaving only small two-leg reach corrections for the pelvis.
    const FTransform Base=Out[0];
    const FQuat Hips=Out[Pelvis].GetRotation();
    FVector Body=Out[Pelvis].GetLocation()*.01;
    const double RestZ=Body.Z;
    FTransform Target[2];
    for(int S=0;S<2;++S)
    {
        const FLeg& L=Legs[S];
        Target[S]=Feet[S].GetRelativeTransform(Base);
        const FVector Offset=Hips.RotateVector(Out[L.Hip].GetLocation()*.01);
        const FVector D=Target[S].GetLocation()-Offset;
        const double Reach=L.Thigh+L.Calf-.00035-.004*Weight;
        const double Limit=D.Z+FMath::Sqrt(FMath::Max(0.,Reach*Reach-FVector::DistSquared2D(Body,D)));
        const double Zone=.002+.032*Weight;
        const double Gap=FMath::Max(0.,Zone-FMath::Abs(Body.Z-Limit));
        Body.Z=FMath::Min(Body.Z,Limit)-Gap*Gap/(4.*Zone);
    }
    Body.Z=FMath::Min(Body.Z,Ceiling-Base.GetLocation().Z);
    Out[Pelvis].SetLocation(Body*100.);
    for(int S=0;S<2;++S)
    {
        const auto& L=Legs[S];
        const FVector Pivot=Body+Hips.RotateVector(Out[L.Hip].GetLocation()*.01);
        const FVector D=Target[S].GetLocation()-Pivot;
        const double Length=FMath::Clamp(D.Size(),.001,L.Thigh+L.Calf-.0001);
        const FVector Axis=D.GetSafeNormal();
        const FQuat Shoe=Target[S].GetRotation();
        const FVector KneeDir=FMath::Lerp(FVector::ForwardVector,Shoe.GetForwardVector(),.38)+
                              FVector(0.,S?.082:-.082,0.);
        const FVector Pole=(KneeDir-(KneeDir|Axis)*Axis).GetSafeNormal();
        const double Along=(L.Thigh*L.Thigh-L.Calf*L.Calf+Length*Length)/(2.*Length);
        const FVector Upper=Axis*Along+Pole*FMath::Sqrt(FMath::Max(0.,L.Thigh*L.Thigh-Along*Along));
        const FVector Lower=Axis*Length-Upper;
        // Shortest-arc correction retains the mocap's axial twist.
        const FQuat OldHip=Hips*Out[L.Hip].GetRotation();
        const FQuat OldKnee=OldHip*Out[L.Knee].GetRotation();
        const FQuat Hip=FQuat::FindBetweenVectors(OldHip.RotateVector(Out[L.Knee].GetLocation()),Upper)*OldHip;
        const FQuat Knee=FQuat::FindBetweenVectors(OldKnee.RotateVector(Out[L.Ankle].GetLocation()),Lower)*OldKnee;
        Out[L.Hip].SetRotation((Hips.Inverse()*Hip).GetNormalized());
        Out[L.Knee].SetRotation((Hip.Inverse()*Knee).GetNormalized());
        Out[L.Ankle].SetRotation((Knee.Inverse()*Shoe).GetNormalized());
        if(!Mage)
        {
            const FQuat Hem=FQuat::Slerp(FQuat::Identity,Out[L.Hip].GetRotation(),Knight?.42:.86);
            Out[L.Hem].SetRotation(FQuat::Slerp(Out[L.Hem].GetRotation(),Hem,Weight));
        }
        else Out[L.Hem].AddToTranslation(FootingUp*((RestZ-Body.Z)*100.));
    }
    if(Mage) Out[Train].AddToTranslation(FootingUp*((RestZ-Body.Z)*100.));
}

void FWyndWalk::Evaluate(const UFigureSteps& Clip,double Seconds,TArrayView<FTransform> Out) const
{
    const double Time=FMath::Fmod(Seconds,Duration);
    const double Blend=Ford?1.:Ease((Time-Join/30.)/(Pace*.42));
    const double Moving=Ford?1.:Ease(((Steps.Last().At-Time)/Pace-.08)/1.76);
    FTransform Feet[2];
    if(Blend<1.)
    {
        const double F=FMath::Min(Time*30.,Approach.Num()-1.00001);
        ReadPose(Clip,F,Out);
        const int32 K=FMath::FloorToInt(F);
        double Height=0.;
        for(int S=0;S<2;++S)
        {
            FTransform Shoe=Foot(Out,S);
            const auto Floor=Mix(Approach[K].Floor[S],Approach[K+1].Floor[S],F-K);
            // Transform around the sole, keeping the original heel roll.
            const FVector Relative=FootingUp*(Shoe.GetLocation().Z-Home.Z);
            Feet[S]=FTransform(Floor.GetRotation()*Shoe.GetRotation(),
                               Floor.GetLocation()+Floor.GetRotation().RotateVector(Relative));
            Height+=Floor.GetLocation().Z*.5;
        }
        FVector P=Out[0].GetLocation();
        P.Z=Height;
        Out[0].SetLocation(P);
    }
    if(Blend>0.)
    {
        int32 I=1;
        while(I+2<Steps.Num() && Time>=Steps[I+1].At) ++I;
        const auto& A=Steps[I];
        const auto& B=Steps[I+1];
        const double T=Unit((Time-A.At)/(B.At-A.At));
        const bool R=Support(I)==1;
        const double Frame=R?FMath::Lerp(double(First),double(Other),T):FMath::Lerp(double(Other),double(Last),T);
        TArray<FTransform,TInlineAllocator<32>> Sample;
        Sample.SetNumUninitialized(Out.Num());
        ReadPose(Clip,Frame,Sample);
        const double Seam=R?T:1.-T;
        if(Seam<.35)
        {
            TArray<FTransform,TInlineAllocator<32>> Alt;
            Alt.SetNumUninitialized(Out.Num());
            ReadPose(Clip,Frame+(R?1.:-1.)*(Last-First),Alt);
            for(int J=1;J<Out.Num();++J) Sample[J]=Mix(Sample[J],Alt[J],.5*Ease(1.-Seam/.35));
        }

        const FPlant& Next=Steps[FMath::Min(I+2,Steps.Num()-1)];
        const double StepSize=FMath::Lerp(FVector::Dist2D(A.Centre,B.Centre),FVector::Dist2D(B.Centre,Next.Centre),Ease(T));
        const double TurnWeight=1.-Ease((StepSize-.14)/.32);
        const double Grade=FMath::Clamp((B.Centre.Z-A.Centre.Z)/.16,-1.,1.);
        const double Before=FMath::Clamp((A.Centre.Z-Steps[I-1].Centre.Z)/.16,-1.,1.);
        const double Incline=FMath::Lerp(Before,Grade,Ease(T*1.5));
        const double Climb=FMath::Max(0.,Incline), Drop=FMath::Max(0.,-Incline);
        // Curve the trajectory through each support, even at the top
        // where the stride shortens into a sequence of turning steps.
        const FVector V0=(B.Centre-Steps[I-1].Centre)*.5;
        const FVector V1=I+2<Steps.Num()?(Steps[I+2].Centre-A.Centre)*.5:FVector::ZeroVector;
        const FQuat Heading=FQuat::Slerp(A.Heading,B.Heading,T);
        FVector Centre=FMath::CubicInterp(A.Centre,V0,B.Centre,V1,T);
        if(!Ford)
        {
            Centre.Z=FMath::Lerp(A.Centre.Z,B.Centre.Z,Ease((T-.19-.105*Grade)/.63));
            Centre.Z=FMath::Lerp(.5*(Approach[0].Floor[0].GetLocation().Z+Approach[0].Floor[1].GetLocation().Z),Centre.Z,Moving);
        }
        const double Shift=Ford?.012:.032+.012*FMath::Abs(Incline);
        Centre+=Heading.GetRightVector()*((R?1.:-1.)*Shift*Moving*FMath::Cos(UE_DOUBLE_PI*T));
        Sample[0]=FTransform(Heading,Centre);

        // Restrict the arm swing through the pivot, keep the head looking
        // ahead of the next step and tip the torso into the ascent.
        const double Idle=Ford?FMath::Fmod(Time/Duration*12.,1.)*Clip.IdleFrames:
            FMath::Fmod((Time-Duration+120.)*30.,double(Clip.IdleFrames));
        const int32 IdleA=FMath::FloorToInt(Idle)%Clip.IdleFrames;
        const int32 IdleB=(IdleA+1)%Clip.IdleFrames;
        for(int J=1;J<Sample.Num();++J)
        {
            const auto Rest=Mix(Clip.Samples[IdleA*Out.Num()+J],Clip.Samples[IdleB*Out.Num()+J],Idle-FMath::FloorToDouble(Idle));
            const double Weight=Ford?(J==Pelvis?.32:.72):Moving;
            Sample[J]=Mix(Rest,Sample[J],Weight*(1.-.52*TurnWeight));
        }
        Sample[Spine].SetRotation(Pitch(.096*Climb+.032*Drop)*Sample[Spine].GetRotation());
        const FQuat LeadTurn=FQuat::Slerp(Heading.Inverse()*FQuat::Slerp(B.Heading,Next.Heading,T),FQuat::Identity,.48);
        Sample[Head].SetRotation(LeadTurn*Pitch(.13*Drop-.06*Climb)*Sample[Head].GetRotation());
        Sample[Pelvis].AddToTranslation(FootingUp*(-1.15*Climb-.8*Drop));
        for(int S=0;S<2;++S)
        {
            const int K=Support(I)==S?I:I-1;
            double Flex=0.;
            const auto Target=Swing(K,T+(I-K),Flex);
            Feet[S]=Blend<1.?Mix(Feet[S],Target,Blend):Target;
            if(Legs[S].Toe>=0) Sample[Legs[S].Toe].SetRotation(Pitch(-Flex));
            if(Mage)
            {
                // Lift the leading folds with the knee. The rear train
                // follows the previous course, including on descent.
                const double Lift=FMath::Max(0.,Feet[S].GetLocation().Z-Centre.Z-Ankle);
                Sample[Legs[S].Hem].AddToTranslation(FootingUp*(100.*(Lift*.43+.11*Climb)));
            }
        }
        if(Mage)
        {
            Sample[Train].SetRotation(Pitch(-.245*Incline)*Sample[Train].GetRotation());
            Sample[Train].AddToTranslation(FVector(-11.*Incline,0.,0.));
        }
        for(int J=0;J<Out.Num();++J) Out[J]=Blend<1.?Mix(Out[J],Sample[J],Blend):Sample[J];
    }
    double Ceiling=1.e5;
    if(!Heights.IsEmpty())
    {
        const double H=Time*Heights.Num()/Duration;
        const int32 K=FMath::FloorToInt(H);
        Ceiling=FMath::Lerp(Heights[K],Heights[(K+1)%Heights.Num()],H-K);
        if(!TrainLift.IsEmpty())
            Out[Train].AddToTranslation(FootingUp*(100.*FMath::Lerp(TrainLift[K],TrainLift[(K+1)%Heights.Num()],H-K)));
    }
    Solve(Out,Feet,Blend*Moving,Ceiling);
    Out[0].ScaleTranslation(100.);
}

bool FWyndWalk::Inspect(const UFigureSteps& Clip,const FWyndSurface& Ground) const
{
    // Independently reconstruct the post-IK ankles. Test the entire path
    // at twice the capture rate, including both seams and the return.
    TArray<FTransform> Pose;
    Pose.SetNum(Clip.Body->GetRefSkeleton().GetNum());
    int32 UpCount=0,DownCount=0,Hits=0;
    double Slip=0.,Depth=0.,Speed=0.,LowTime=0.,At=0.,Seam=0.;
    FVector Previous=FVector::ZeroVector;
    int32 K=1;
    for(int J=0;J<=FMath::CeilToInt(Duration*60.);++J)
    {
        const double Time=J/60.;
        Evaluate(Clip,Time,Pose);
        for(const auto& B:Pose) if(B.ContainsNaN() || !B.IsRotationNormalized()) return false;
        Pose[0].ScaleTranslation(.01);
        const FVector Hip=(Metres(Pose[Pelvis])*Pose[0]).GetLocation();
        if(J && FMath::Abs(Hip.Z-Previous.Z)>Speed){Speed=FMath::Abs(Hip.Z-Previous.Z);At=Time;}
        if(J && Time>=Duration) Seam=(Hip-Previous).Size();
        Previous=Hip;
        if(Time<Steps[1].At+Pace || Time>=Steps.Last().At) continue;
        while(K+1<Steps.Num() && Time>Steps[K+1].At) ++K;
        const double T=(Time-Steps[K].At)/(Steps[K+1].At-Steps[K].At);
        if(T<.17)
        {
            const auto Shoe=Foot(Pose,Support(K));
            Slip=FMath::Max(Slip,(Shoe.TransformPosition(-FootingUp*Ankle)-Steps[K].Sole.GetLocation()).Size());
            ++Hits;
        }
        for(int S=0;S<2;++S)
        {
            const auto Shoe=Foot(Pose,S);
            const FVector Ball(Knight?.152:.16,0.,-Ankle);
            const FQuat Bend=Legs[S].Toe<0?FQuat::Identity:Pose[Legs[S].Toe].GetRotation();
            const FVector Toe=Ball+Bend.RotateVector(FVector(.088,0.,.004));
            for(FVector Probe:{FVector(-.067,0.,-Ankle),Ball,Toe})
            {
                const FVector P=Shoe.TransformPosition(Probe);
                const double Error=(Ford?Masonry::Understory::FloorAt(P.X,P.Y):Ground.Height(P))-P.Z;
                if(Error>Depth) {Depth=Error; LowTime=Time;}
            }
        }
    }
    for(int J=2;J<Steps.Num();++J)
    {
        const int Delta=Steps[J].Tread-Steps[J-1].Tread;
        if(Delta==1) ++UpCount;
        if(Delta==-1) ++DownCount;
    }
    const bool Good=(Ford || (UpCount==7 && DownCount==7)) && Hits>140 && Slip<.001 && Speed<.022 && Seam<(Ford?.014:.004) &&
                    Depth<.012;
    UE_LOG(LogTemp,Display,TEXT("WYND_IK %s %s enter=%.2f exit=%.2f duration=%.2f up=%d down=%d holds=%d slip=%.3fmm depth=%.1fmm@%.3f dz=%.2fcm@%.3f seam=%.2fmm"),
        *Clip.GetName(),Good?TEXT("PASS"):TEXT("FAIL"),Enter,Leave,Duration,UpCount,DownCount,Hits,
        Slip*1000.,Depth*1000.,LowTime,Speed*100.,At,Seam*1000.);
    return Good;
}
