#include "VillageStreet.h"
#include "VillageWalk.h"
#include "FigureSteps.h"
#include "Survey.h"
#include "Engine/SkeletalMesh.h"

namespace
{
    double EaseStreet(double U) {U=FMath::Clamp(U,0.,1.);return U*U*(3.-2.*U);}
    FQuat PitchBoot(double Angle) {return FQuat(FVector::RightVector,Angle);}
    FQuat FaceStreet(double Angle) {return FQuat(FVector::UpVector,Angle);}
}

bool FVillageStreet::Read(const TMap<FName,TArray<FTransform>>& Models,const UFigurePaving* Road,const Masonry::Batch& Mesh)
{
    if(!Road || Road->Heights.Num()!=Road->RoadSamples) return false;
    const FVector Wynd=Survey::WyndSpawn()/Survey::WorldScale;
    bool ReachedBend=false;
    int Flights=0;
    // Keep the route on the residential blocks. Leave out the bend
    // into High Wynd, its stair approaches and the inn landing.
    for(const auto& S:Survey::Streets())
    {
        if(S.Type!=Survey::Main) continue;
        if(FVector::Dist2D(S.B,Wynd)<40.)
        {
            if(Corners.Num()<5 || !Corners.Last().Equals(S.A,.01) || Guide.Last().Stair) return false;
            const FVector Back=Corners[Corners.Num()-2]-S.A;
            if(Back.Size2D()<8.) return false;
            Guide.Last().Centre=Corners.Last()=S.A+Back*(4./Back.Size2D());
            ReachedBend=true;
            break;
        }
        const FVector Span=S.B-S.A,D=Span.GetSafeNormal2D();
        const FQuat Forward=D.Rotation().Quaternion();
        if(Corners.IsEmpty())
        {
            // Skip the bridgehead and start four metres into the first
            // block of houses. All destinations and turns use this path.
            if(Survey::OnBridge(S.A.X,S.A.Y)) continue;
            const FVector Frontage=S.A+Span*(4./Span.Size2D());
            Guide.Add({Frontage,Forward});
            Corners.Add(Frontage);
        }
        else if(!Corners.Last().Equals(S.A,.01)) return false;
        if(Span.Z>.193*Span.Size2D())
        {
            TArray<FFlag> Row;
            for(FName Key:{FName(TEXT("ValeTreadA")),FName(TEXT("ValeTreadB"))})
            {
                const auto* Tiles=Models.Find(Key);
                if(!Tiles) continue;
                for(const auto& T:*Tiles)
                {
                    const FVector Base=T.GetLocation()/Survey::WorldScale;
                    if((T.GetRotation().GetForwardVector()|D)<.9999 || FMath::Abs(((Base-S.A)^D).Z)>.05) continue;
                    const double U=((Base-S.A)|D)/Span.Size2D();
                    if(U>0. && U<1. && FMath::Abs(Base.Z-S.A.Z-U*Span.Z)<.2) Row.Add({Base,Forward,true});
                }
            }
            Row.Sort([D](const FFlag& A,const FFlag& B){return ((B.Centre-A.Centre)|D)>0.;});
            if(Row.Num()<12) return false;
            if(FVector::Dist2D(Guide.Last().Centre,Row[0].Centre)<.40) Guide.Pop();
            Guide.Append(Row);
            ++Flights;
        }
        if(FVector::Dist2D(Guide.Last().Centre,S.B)>.4) Guide.Add({S.B,Forward});
        Corners.Add(S.B);
    }
    double Length=0.;
    for(int I=1;I<Corners.Num();++I) Length+=FVector::Dist(Corners[I-1],Corners[I]);
    UE_LOG(LogTemp,Display,TEXT("VILLAGE_STREET residential blocks %.1fm flights=%d marks=%d"),Length,Flights,Guide.Num());
    return ReachedBend && Flights>0 && Surface.Read(Models,Corners.Last(),Road,&Mesh);
}

double FVillageStreet::RangeSquared(FVector P) const
{
    double Best=DBL_MAX;
    for(int I=1;I<Corners.Num();++I)
        Best=FMath::Min(Best,FMath::PointDistToSegmentSquared(P,Corners[I-1],Corners[I]));
    return Best;
}

bool FVillageStreet::FErrand::Begin(const FVillageStreet& Street,const UFigureSteps& Clip,int32 Index)
{
    Person=Index;
    const auto& Ref=Clip.Body->GetRefSkeleton();
    Spine=Ref.FindBoneIndex(TEXT("spine"));
    Head=Ref.FindBoneIndex(TEXT("head"));
    Neck=Ref.FindBoneIndex(TEXT("neck"));
    Chest=Ref.FindBoneIndex(TEXT("chest"));
    if(Spine<0 || Head<0 || Neck<0 || Chest<0) return false;
    for(int I=0;I<2;++I)
    {
        EyeBones[I]=Ref.FindBoneIndex(I?TEXT("Gaze.R"):TEXT("Gaze.L"));
        if(EyeBones[I]<0) return false;
        Front[I]=Ref.FindBoneIndex(I?TEXT("Front.R"):TEXT("Front.L"));
        Back[I]=Ref.FindBoneIndex(I?TEXT("Back.R"):TEXT("Back.L"));
        Skirt[I]=Ref.FindBoneIndex(I?TEXT("BackLow.R"):TEXT("BackLow.L"));
        if(Front[I]<0 || Back[I]<0 || (Person==2 && Skirt[I]<0)) return false;
    }
    Random.Initialize(63317+Index*491);
    Attention.Initialize(7621+Index*18);
    Pace=Clip.WalkFrames/120.;
    Clock=2.38*Index;
    // Space the flags to suit each person's own stride. Never interpolate
    // an extra step between consecutive treads.
    Path.Add(Street.Guide[0]);
    for(int J=1;J<Street.Guide.Num();++J)
    {
        const auto& A=Street.Guide[J-1];
        const auto& B=Street.Guide[J];
        const double Length=FVector::Dist2D(A.Centre,B.Centre);
        const bool Steep=FMath::Abs(B.Centre.Z-A.Centre.Z)>.17*Length;
        const double Step=Steep?.455:Clip.Stride*.25;
        // Leave room for the whole boot below the first riser.
        const double Lead=Steep && B.Stair && !A.Stair?.57:0.;
        const int N=A.Stair && B.Stair && Length<.8?1:FMath::Max(1,FMath::RoundToInt((Length-Lead)/Step)+(Lead>0.));
        for(int K=1;K<N;++K)
        {
            const double U=Lead>0.?(1.-Lead/Length)*K/(N-1):double(K)/N;
            Path.Add({FMath::Lerp(A.Centre,B.Centre,U),B.Heading});
        }
        Path.Add(B);
    }
    // Round the corners over several steps. Drift across the paving much
    // more gently on stairs, where even the trailing boot needs a full tread.
    const double Lane[]={-.99,.06,1.07};
    const auto Line=Path;
    double Distance=0.;
    for(int I=0;I<Path.Num();++I)
    {
        auto& P=Path[I];
        if(I) Distance+=FVector::Dist2D(Line[I-1].Centre,P.Centre);
        if(!P.Stair)
        {
            const FVector A=Line[FMath::Max(I-3,0)].Centre;
            const FVector B=Line[FMath::Min(I+3,Line.Num()-1)].Centre;
            P.Heading=(B-A).GetSafeNormal2D().Rotation().Quaternion();
            if(I>=3 && I<Path.Num()-3 && !Line[I-3].Stair && !Line[I+3].Stair)
                P.Centre=.25*(A+B)+.5*P.Centre;
        }
        double Offset=Lane[Index]+.15*FMath::Sin(.29*Distance+2.4*Index)+.087*FMath::Sin(.71*Distance+Index);
        // Avoid cutting over the steep side triangle on the inside of
        // a bend. Ease back out onto the flags over the next few metres.
        if(I>0 && I+1<Line.Num())
        {
            const FVector Before=(P.Centre-Line[FMath::Max(0,I-7)].Centre).GetSafeNormal2D();
            const FVector After=(Line[FMath::Min(Line.Num()-1,I+7)].Centre-P.Centre).GetSafeNormal2D();
            Offset*=1.-.72*EaseStreet(((Before^After).Z*Offset)/.52);
        }
        P.Centre+=P.Heading.GetRightVector()*Offset;
    }
    for(int I=1;I<Path.Num()-1;++I)
        if(!Path[I].Stair) Path[I].Heading=(Path[I+1].Centre-Path[I-1].Centre).GetSafeNormal2D().Rotation().Quaternion();
    // Use three separate rows of houses, with room to turn at either end.
    const FVector Homes[]={FMath::Lerp(Street.Corners.Last(1),Street.Corners.Last(),.82),
                           FMath::Lerp(Street.Corners[3],Street.Corners[4],.28),
                           FMath::Lerp(Street.Corners[0],Street.Corners[1],.39)};
    int Start=0;
    for(int I=1;I<Path.Num();++I)
        if(FVector::DistSquared2D(Path[I].Centre,Homes[Index])<FVector::DistSquared2D(Path[Start].Centre,Homes[Index])) Start=I;
    Direction=Index==1?1:-1;
    const int Goal=Index==2?0:Start+Direction*(Index==0?28:43);
    if(!Path.IsValidIndex(Goal) || FMath::Abs(Goal-Start)<6) return false;
    Plan(Street,Start,Goal);
    Elapsed=Index==1?1.1:Index==2?.36:0.;
    Locate();
    Arrival=Root;
    UE_LOG(LogTemp,Display,TEXT("VILLAGE_ARRIVE %d %s stride=%.3f count=%d"),Index,*Root.GetLocation().ToString(),Clip.Stride*.25,Path.Num());
    return true;
}

FVillageStreet::FMark FVillageStreet::FErrand::Place(const FVillageStreet& Street,int32 I,int32 K,FQuat Heading,bool Together) const
{
    FVector Point=Path[I].Centre;
    const double Sign=(K&1)?1.:-1.;
    const FVector Forward=Heading.GetForwardVector();
    // On a flat run let the ankle pass closer beneath the hip. At a
    // stair lip keep the whole boot centred over the tread.
    const double Setback=Person!=0 && !Path[I].Stair && !Together?.028:.063;
    const FVector Shoe=Point+Heading.GetRightVector()*(Sign*(Together?.104:Person==2?.062:.076))
                         -Forward*(Setback-(Together?.019*Sign:0.));
    // This is the only surface sampling in normal play, when choosing
    // the next errand. Both feet keep their own plane until they lift.
    FTransform Floor=Street.Surface.Sole(Shoe,Forward);
    // The villagers' boots are shorter and narrower than the armoured
    // figures' soles. Retain the tilt, then fit the actual tread points.
    double Contact=-1.;
    for(FVector Local:{FVector(-.066,-Sign*.009,0.),FVector(.03,Sign*.004,0.),
                       FVector(.13,Sign*.018,0.),FVector(.149,Sign*.021,.0002),FVector(.201,Sign*.028,.012)})
    {
        const FVector Probe=Floor.TransformPosition(Local);
        Contact=FMath::Max(Contact,Street.Surface.Height(Probe)-Probe.Z);
    }
    Floor.AddToTranslation(FVector::UpVector*Contact);
    Point.Z=Street.Surface.Height(Point);
    return {Point,Heading,Floor,I,0.};
}

void FVillageStreet::FErrand::Plan(const FVillageStreet& Street,int32 Start,int32 Destination)
{
    Next=Destination;
    const int Previous=Direction;
    Direction=Next>Start?1:-1;
    Turn=Direction==Previous?0:5;
    const int N=Turn+FMath::Abs(Next-Start);
    Track.Reset();
    const double Tempo=Pace*Random.FRandRange(.958f,1.106f);
    const double TurnSign=Random.FRand()<.5?-1.:1.;
    double T=0.;
    for(int K=-1;K<=N+1;++K)
    {
        const int I=Start+Direction*FMath::Clamp(K-Turn,0,N-Turn);
        const auto& Flag=Path[I];
        const bool Turning=K<Turn;
        FQuat Heading=Flag.Heading*FaceStreet((Turning?Previous:Direction)<0?UE_DOUBLE_PI:0.);
        if(Turning && K>0) Heading=Heading*FaceStreet(TurnSign*UE_DOUBLE_PI*K/Turn);
        auto M=Place(Street,I,K,Heading,K<=Turn || K>=N);
        const bool Stair=Flag.Stair;
        // Take a little more time to transfer weight on sloping landings,
        // especially where the grade changes at a bend.
        const auto& Before=Path[FMath::Max(I-1,0)];
        const auto& After=Path[FMath::Min(I+1,Path.Num()-1)];
        const double Grade=FMath::Abs(After.Centre.Z-Before.Centre.Z)*.5;
        const double Effort=1.+.16*EaseStreet((Grade-.035)/.074);
        const double Period=Tempo*(Turning?.72:Stair?(Direction>0?1.21:1.17):Effort)*
                            (1.+.021*FMath::Sin(K*1.71+Person)+.037*FMath::Sin(.27*K+Start));
        if(K==-1) M.At=-.5*Period;
        else
        {
            if(K==0) T=.5*Period;
            M.At=T;
            T+=Period;
        }
        Track.Add(M);
    }
    Elapsed=0.;
    End=At(N).At+.86*(At(N+1).At-At(N).At);
    Rest=Random.FRandRange(2.3f,6.8f)+(Person==0?1.6:0.)+(Random.FRand()<.16f?3.7:0.);
    Sway=Random.FRandRange(-.29f,.29f);
}

int32 FVillageStreet::FErrand::Destination(const FVillageStreet& Street,int32 Start,int32 Heading) const
{
    // Usually carry on after a rest. Prefer landings and free stretches
    // of street. The others' destinations are soft reservations, so people
    // can still pass one another along the street.
    const int Preferred=Random.FRand()<.79f?Direction:-Direction;
    const int Length=Random.RandRange(19,72);
    double Best=DBL_MAX;
    int Goal=Start;
    for(int Sign:{-1,1})
    {
        if(Heading && Heading!=Sign) continue;
        for(int Run=6;Run<=85 && Path.IsValidIndex(Start+Run*Sign);++Run)
        {
            const int I=Start+Run*Sign;
            double Score=FMath::Abs(Length-Run)+(Sign==Preferred?0.:23.)+(Path[I].Stair?25.:0.);
            for(const auto& Other:Street.Walks)
            {
                if(Other.Person==Person || Other.Path.IsEmpty()) continue;
                const FVector P=Path[I].Centre;
                Score+=2.4*FMath::Max(0.,48.-FVector::Dist2D(P,Other.Path[Other.Next].Centre));
                Score+=.68*FMath::Max(0.,34.-FVector::Dist2D(P,Other.Root.GetLocation()));
            }
            if(Score<Best){Best=Score;Goal=I;}
        }
    }
    return Goal;
}

bool FVillageStreet::FErrand::StopSoon(const FVillageStreet& Street,double Pause)
{
    if(Beat<=Turn || Beat>=LastStep()-3.) return false;
    // Finish the step in progress and gather the other boot beside it.
    // Keep both timestamps so the old swing still lands at the same time.
    const int Finish=FMath::CeilToInt(Beat+.64);
    const FQuat Heading=At(Finish).Heading;
    Next=At(Finish).Station;
    Track.SetNum(Finish+3,EAllowShrinking::No);
    for(int J=Finish;J<=Finish+1;++J)
    {
        const double T=At(J).At;
        Track[J+1]=Place(Street,Next,J,Heading,true);
        Track[J+1].At=T;
    }
    End=At(Finish).At+.86*(At(Finish+1).At-At(Finish).At);
    Rest=Pause;
    return true;
}

void FVillageStreet::FErrand::Advance(const FVillageStreet& Street,double Dt,const FVector* Player)
{
    Clock+=Dt;
    Elapsed+=Dt;
    if(Elapsed>=End+Rest)
    {
        const int Start=Next;
        int Away=0;
        if(Player && FVector::Dist(*Player,Root.GetLocation())<2.6)
        {
            const FVector To=*Player-Root.GetLocation();
            const auto& Along=Path[Start].Heading;
            if(FMath::Abs(To|Along.GetRightVector())<.72)
                Away=(To|Along.GetForwardVector())>0.?-1:1;
        }
        const int Goal=Destination(Street,Start,Away);
        if(Goal==Start)
        {
            Rest+=1.5;
            return;
        }
        const double Carry=Elapsed-End-Rest;
        Plan(Street,Start,Goal);
        Elapsed=Carry;
    }
    Locate();
    if(Player && Beat>Turn && Beat<LastStep()-3.)
    {
        const FVector To=*Player-Root.GetLocation();
        const FQuat Facing=Root.GetRotation();
        const double Ahead=To|Facing.GetForwardVector();
        if(Ahead>.25 && Ahead<2.14 && FMath::Abs(To|Facing.GetRightVector())<.62 && FMath::Abs(To.Z)<2.1)
            StopSoon(Street,Random.FRandRange(2.1f,4.5f));
    }
}

void FVillageStreet::FErrand::Observe(const FVillageStreet& Street,double Dt,FVector Eye,bool Passing,
                                      TFunctionRef<bool(FVector)> HasSight)
{
    const double Height[]={1.53,1.65,1.54};
    const FVector Face=Root.TransformPosition(FVector(.08,0.,Height[Person]));
    const FVector To=Root.InverseTransformVector(Eye-Face);
    const double Distance=To.Size();
    if(Distance>9.) Encounter=false;
    if(Distance>9. && Interest<.001 && Clock>=LookUntil) return;
    const double Bearing=FMath::Atan2(To.Y,To.X);
    const bool Near=Distance<6.8 && Distance>.55 && FMath::Abs(To.Z)<2.5 && FMath::Abs(Bearing)<1.52;
    // A walker can also come across a stationary player as they draw
    // alongside. Two people standing still never trigger a new encounter.
    const bool DrawingNear=Movement>.7 && Distance<4.9 && To.X>.6;
    const bool CanNotice=Near && (Passing || DrawingNear) && !Encounter && Clock>=Rearm && TurnWeight<.15;
    if((CanNotice || Clock<LookUntil) && Clock>=SightAt)
    {
        Clear=Distance<8. && HasSight(Face);
        SightAt=Clock+.16;
    }
    if(CanNotice && Clear)
    {
        // One decision per pass, from a stream independent of the errands.
        Encounter=true;
        const float Choice=Attention.FRand();
        Rearm=Clock+Attention.FRandRange(12.f,23.f);
        if(Choice<.78f)
        {
            LookFrom=Clock+Attention.FRandRange(.1f,.27f);
            const bool Halt=Choice<.34f && Distance>2.5 &&
                            StopSoon(Street,Attention.FRandRange(1.7f,3.3f));
            LookUntil=Halt?Clock+End-Elapsed+Rest-.36:LookFrom+Attention.FRandRange(1.1f,2.05f);
            if(Elapsed>=End) Rest=FMath::Max(Rest,Elapsed-End+LookUntil-Clock+.22);
        }
    }
    // Let go before the rear seam. Never track a hidden player or spin
    // the head across the back of the shoulders as they pass.
    if(!Clear || Distance>8. || FMath::Abs(Bearing)>1.98 || TurnWeight>.4) LookUntil=0.;
    const bool Watching=Clock>=LookFrom && Clock<LookUntil && Distance>.35;
    const double Weight=Watching?1.-EaseStreet((FMath::Abs(Bearing)-1.55)/.43):0.;
    const double Follow=1.-FMath::Exp(-(Watching?7.8:5.7)*Dt);
    Interest+=Follow*(Weight-Interest);
    const double Aim=FMath::Clamp(Bearing,-1.22,1.22)*Weight;
    const double Tilt=FMath::Clamp(FMath::Atan2(To.Z,To.Size2D()),-.38,.43)*Weight;
    Yaw+=FMath::Clamp(Follow*(Aim-Yaw),-Dt*3.4,Dt*3.4);
    Pitch+=Follow*(Tilt-Pitch);
}

void FVillageStreet::FErrand::Locate()
{
    const int N=LastStep();
    int K=-1;
    while(K<N && At(K+1).At<Elapsed) ++K;
    Beat=K+FMath::Clamp((Elapsed-At(K).At)/(At(K+1).At-At(K).At),0.,K<N?1.:.86);
    Movement=EaseStreet((Beat+.5)/1.17)*EaseStreet((N+.86-Beat)/1.34);
    TurnWeight=Turn?EaseStreet((Beat+.5)/.86)*EaseStreet((Turn+.75-Beat)/1.25):0.;
    // A centred quadratic blend rounds grade changes over one footprint.
    // Both end poses have zero velocity. Do not ease every walking step.
    const int Mid=FMath::Clamp(FMath::RoundToInt(Beat),0,N);
    const double V=FMath::Clamp(Beat-Mid,-.5,.5);
    const FMark& A=At(Mid-1);
    const FMark& B=At(Mid);
    const FMark& C=At(Mid+1);
    const double Prior=.5*FMath::Square(.5-V),After=.5*FMath::Square(.5+V);
    const FVector Location=B.Centre+(A.Centre-B.Centre)*Prior+(C.Centre-B.Centre)*After;
    const FQuat Facing=FQuat::Slerp(FQuat::Slerp(B.Heading,A.Heading,Prior/(1.-After)),C.Heading,After);
    Root=FTransform(Facing,Location);
    Climb=FMath::Clamp(((B.Centre.Z-A.Centre.Z)*(.5-V)+(C.Centre.Z-B.Centre.Z)*(.5+V))/.16,-1.,1.);
}

FTransform FVillageStreet::FErrand::Boot(int32 Side,double Ankle,double& Flex) const
{
    int K=FMath::FloorToInt(Beat);
    if((K&1)!=Side) --K;
    const double Phase=Beat-K;
    const FMark& A=At(K);
    const FMark& B=At(K+2);
    const bool Still=K< -1 || K>=LastStep();
    const bool Pivot=K<Turn && Turn>0;
    const double DZ=B.Floor.GetLocation().Z-A.Floor.GetLocation().Z;
    const double Up=EaseStreet((DZ-.03)/.12),Down=EaseStreet((-DZ-.03)/.12);
    const double Level=K<0?.84:Person==0?.745:Person==1?.652:.695;
    const double Release=FMath::Lerp(Level,K<0?.69:.536,Up);
    const double U=EaseStreet((Phase-Release)/(1.5-Release));
    const double Arc=4.*U*(1.-U);
    const double Effort=Still?0.:Pivot?.34:K<0 || K==LastStep()-1?.64:1.;
    // On ascent lift before advancing over the nosing. On descent keep
    // the heel up until it has passed the previous tread.
    const double Ahead=EaseStreet((Phase-Release)/(1.425-Release));
    const double Travel=Ahead-.70*Up*Ahead*(1.-Ahead)+.32*Down*Ahead*(1.-Ahead);
    const double Rise=U+(.88*Up-.88*Down)*U*(1.-U);
    const FQuat Heading=FQuat::Slerp(A.Floor.GetRotation(),B.Floor.GetRotation(),U);
    FVector P=FMath::Lerp(A.Floor.GetLocation(),B.Floor.GetLocation(),Travel);
    // Clear the far lip of a recessed joint before the toe swings over
    // it. Use the intervening footprint, already fitted to the stones.
    const double Lip=At(K+1).Floor.GetLocation().Z-A.Floor.GetLocation().Z-.5*DZ;
    const double Lift=FMath::Clamp(FMath::Abs(Lip)-.005,0.,.033);
    P.Z=A.Floor.GetLocation().Z+Rise*DZ+Arc*((Person==0?.045:.052)+.12*Up+.081*Down+Lift);
    // On the downhill setts let the heel roll down past the high edge
    // before bringing the sole level. Finish before single support.
    const double Settle=.11+.09*Down;
    P.Z+=.023*EaseStreet((Phase-1.18)/.17)*(1.-EaseStreet((Phase-1.39)/Settle));
    P.Z+=.004*EaseStreet((Phase-.18)/.17)*(1.-EaseStreet((Phase-.62)/.19));
    P.Z+=.013*EaseStreet((Phase-.60)/.19)*(1.-EaseStreet((Phase-.82)/.21));
    P+=Heading.GetRightVector()*((Side?1.:-1.)*Arc*(Pivot?.05:.019));
    if(Still) P=(K< -1?B:A).Floor.GetLocation();
    const double Push=EaseStreet((Phase-(K<0?.49:.18))/(K<0?.31:Release-.11))*(1.-EaseStreet((U-.045)/.66));
    const double Heel=EaseStreet((U-.63)/.36)*(1.-EaseStreet((Phase-1.5)/.177));
    const double Tilt=Effort*(((Person==0?.64:.79)+.12*Up)*Push-(.202-.14*Down)*Heel);
    Flex=FMath::Max(0.,Tilt)*(1.-EaseStreet((U-.025)/.50));
    const double Toe=Tilt-Flex;
    const FVector Anchor(Tilt>0.? .13:-.066,0.,0.);
    const FQuat Roll=PitchBoot(Tilt);
    FVector Offset=Anchor+Roll.RotateVector(FVector(0.,0.,Ankle)-Anchor);
    Offset.Z+=FMath::Max(.018*FMath::Sin(Toe),.071*FMath::Sin(Toe)-.012*FMath::Cos(Toe));
    P.Z-=.001;
    const FQuat Floor=Still?(K< -1?B:A).Floor.GetRotation():Heading;
    return FTransform(Floor*Roll,P+Floor.RotateVector(Offset));
}

void AVillageWalk::StreetPose(int32 Index,TArrayView<FTransform> Pose) const
{
    const auto& Walk=Street->Walks[Index];
    const auto& Clip=*Clips[Index];
    const FStance& Bind=Stances[Index];
    const double Move=Walk.Movement*(1.-.69*Walk.TurnWeight);
    const double Key=FMath::Fmod((Walk.Beat+.5)*.25,1.)*Clip.WalkFrames;
    Clip.Loop(Clip.IdleFrames,Clip.WalkFrames,Key,Pose.Num()).Write(Pose);
    if(Move<1.)
    {
        const double Wait=FMath::Fmod(30.*Walk.Clock,double(Clip.IdleFrames));
        const auto Idle=Clip.Loop(0,Clip.IdleFrames,Wait,Pose.Num());
        for(int32 J=0;J<Pose.Num();++J) Pose[J].BlendWith(Idle[J],1.-Move);
    }
    const double Climb=Walk.Climb;
    const int K=FMath::FloorToInt(Walk.Beat);
    const auto Ahead=FQuat::Slerp(Walk.At(K+1).Heading,Walk.At(K+2).Heading,Walk.Beat-K);
    const double Lead=(Walk.Root.GetRotation().Inverse()*Ahead).Rotator().Yaw;
    const double Glance=EaseStreet(FMath::Min(Walk.Elapsed,Walk.End+Walk.Rest-Walk.Elapsed)/1.15);
    const double Look=Walk.Sway*(1.-Walk.Movement)*Glance+FMath::Clamp(Lead*.005,-.33,.33)*Walk.TurnWeight;
    Pose[Walk.Spine].SetRotation(FaceStreet(.27*Look)*PitchBoot(.103*FMath::Abs(Climb))*Pose[Walk.Spine].GetRotation());
    Pose[Walk.Head].SetRotation(FaceStreet(Look)*PitchBoot(-.089*Climb)*Pose[Walk.Head].GetRotation());
    const FQuat Hips=Pose[Bind.Pelvis].GetRotation();
    if(Walk.Interest>.001)
    {
        // Compensate for the authored idle glance without losing its
        // breathing, head roll or blinks. Share the turn through the torso.
        const FQuat Animated=Hips*Pose[Walk.Spine].GetRotation()*Pose[Walk.Chest].GetRotation()*
                             Pose[Walk.Neck].GetRotation()*Pose[Walk.Head].GetRotation();
        const FRotator Base=Animated.Rotator();
        const double Yaw=Walk.Yaw-Walk.Interest*FMath::DegreesToRadians(Base.Yaw);
        const double Pitch=Walk.Pitch-Walk.Interest*FMath::DegreesToRadians(Base.Pitch);
        auto TurnBone=[&](int J,double Horizontal,double Vertical)
        {
            const FQuat Q=FaceStreet(Yaw*Horizontal)*PitchBoot(-Pitch*Vertical);
            Pose[J].SetRotation((Q*Pose[J].GetRotation()).GetNormalized());
        };
        const double Torso=.25-.13*Walk.Movement;
        TurnBone(Walk.Spine,Torso*.4,.035);
        TurnBone(Walk.Chest,Torso*.6,.065);
        TurnBone(Walk.Neck,.25,.28);
        TurnBone(Walk.Head,.59-Torso,.43);
        for(int J:Walk.EyeBones) TurnBone(J,.16,.19);
    }
    FVector Body=Pose[Bind.Pelvis].GetLocation()/Survey::WorldScale;
    Body.Z-=.016*FMath::Abs(Climb);
    // Start loading the lower foot while the knee on the high tread
    // is still bent. Don't leave the full drop to the reach limiter.
    const double Land=.5-.5*FMath::Cos(2.*UE_DOUBLE_PI*(Walk.Beat+.025));
    Body.Z-=FMath::Max(-Climb,0.)*(.024+.052*Land);
    FTransform Feet[2];
    // Solve both legs against the same pelvis. Cap reach before bending
    // either knee so the leg behind cannot pull a planted sole off a step.
    for(int S=0;S<2;++S)
    {
        const FLeg& Leg=Bind.Legs[S];
        double Flex=0.;
        Feet[S]=Walk.Boot(S,.002-Pose[Leg.Toe].GetLocation().Z/Survey::WorldScale,Flex).GetRelativeTransform(Walk.Root);
        Pose[Leg.Toe].SetRotation(PitchBoot(-Flex));
        const FVector Goal=Feet[S].GetLocation()-Hips.RotateVector(Pose[Leg.Hip].GetLocation()/Survey::WorldScale);
        const double Reach=(Pose[Leg.Knee].GetLocation().Size()+Pose[Leg.Ankle].GetLocation().Size())/Survey::WorldScale-.001;
        const double Ceiling=Goal.Z+FMath::Sqrt(FMath::Max(0.,Reach*Reach-FVector::DistSquared2D(Goal,Body)));
        const double Gap=FMath::Max(.018-FMath::Abs(Body.Z-Ceiling),0.);
        Body.Z=FMath::Min(Body.Z,Ceiling)-Gap*Gap/.072;
    }
    Pose[Bind.Pelvis].SetLocation(Body*Survey::WorldScale);
    for(int S=0;S<2;++S)
    {
        const FLeg& Leg=Bind.Legs[S];
        const FVector Hip=Body+Hips.RotateVector(Pose[Leg.Hip].GetLocation()/Survey::WorldScale);
        const FVector Goal=Feet[S].GetLocation()-Hip;
        const double D=Goal.Size();
        const FVector Axis=Goal/D;
        const FVector Forward=FVector::ForwardVector+.38*Feet[S].GetRotation().GetForwardVector()+FVector(0.,S?.118:-.118,0.);
        const FVector Pole=(Forward-Axis*(Axis|Forward)).GetSafeNormal();
        const FQuat Thigh=Hips*Pose[Leg.Hip].GetRotation();
        const FQuat Shin=Thigh*Pose[Leg.Knee].GetRotation();
        const FVector A=Thigh.RotateVector(Pose[Leg.Knee].GetLocation()/Survey::WorldScale);
        const FVector B=Shin.RotateVector(Pose[Leg.Ankle].GetLocation()/Survey::WorldScale);
        const double Along=(A.SizeSquared()-B.SizeSquared()+D*D)/(2.*D);
        const FVector Knee=Axis*Along+Pole*FMath::Sqrt(FMath::Max(0.,A.SizeSquared()-Along*Along));
        const FQuat Upper=FQuat::FindBetweenVectors(A,Knee)*Thigh;
        const FQuat Lower=FQuat::FindBetweenVectors(B,Goal-Knee)*Shin;
        Pose[Leg.Hip].SetRotation((Hips.Inverse()*Upper).GetNormalized());
        Pose[Leg.Knee].SetRotation((Upper.Inverse()*Lower).GetNormalized());
        Pose[Leg.Ankle].SetRotation((Lower.Inverse()*Feet[S].GetRotation()).GetNormalized());
        // Carry the existing cloth tracks with the additional knee lift.
        const double Extra=FMath::Clamp(Knee.X-A.X,-.11,.23);
        auto& Panel=Pose[Walk.Front[S]];
        Panel.SetRotation(PitchBoot(-Extra*1.75)*Panel.GetRotation());
        if(Walk.Skirt[S]!=INDEX_NONE)
        {
            const double Lift=FMath::Max(0.,Feet[S].GetLocation().Z-.091);
            Panel.AddToTranslation(FVector::UpVector*(Lift*.38+.048*FMath::Max(0.,Climb))*Survey::WorldScale);
            Pose[Walk.Skirt[S]].AddToTranslation(FVector::UpVector*(.16*FMath::Max(0.,-Climb)+.018)*Survey::WorldScale);
        }
    }
}
