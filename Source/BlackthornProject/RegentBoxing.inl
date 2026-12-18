// The sword and the gauntlets share the articulated plate solver in
// RegentPose.cpp. All targets here are in the knight's unscaled root frame.
void URegentVigil::BoxingPose(const FVector& ReadyGrip,const FQuat& ReadySteel,double Resting,double LeanSide,
    double PassTime,double NextSide)
{
    const bool CastBlade=Act==EAct::Hurl;
    const bool TakeBlade=Act==EAct::Recover;
    const bool Punch=Act==EAct::Cut && AttackKind==EAttack::Hook;
    const bool Teep=Act==EAct::Cut && AttackKind==EAttack::Teep;
    const bool RisingBlow=Punch && Uppercut;
    const double T=CastBlade?Age/HurlTime:TakeBlade?Age/RecoverTime:(Punch || Teep)?StrikePhase(Age):0.;
    auto At=[T](double A,double B){return Ease(A,B,T);};
    auto Pulse=[&](double A,double B,double C,double D){return At(A,B)-At(C,D);};
    auto& Bones=Armour->BoneSpaceTransforms;
    const auto& Ref=Armour->GetSkinnedAsset()->GetRefSkeleton();
    FPlatePose P{Bones,Ref};
    const FQuat Body=Twist(Facing);
    const FQuat Eyes=P.At(Head).GetRotation();
    const FQuat Back=P.At(Cape).GetRotation(),Tail=P.At(Train).GetRotation();
    const double CastWeight=CastBlade?At(0.,.266):0.;
    const double Claim=TakeBlade?1.-At(.72,1.):0.;
    const double Weight=CastBlade?CastWeight:TakeBlade?Claim:(Punch || Teep)?1.:Boxing;
    const double ReachBack=CastBlade?Pulse(.0,.276,.291,.498):0.;
    const double CastDrive=CastBlade?Pulse(.272,.504,.608,.947):0.;
    const double Grade=CastBlade?FirstAim.Z-Feet.Z:0.;
    const double Level=FMath::Clamp(.23*Grade,-.09,.09);
    const double ReleaseHeight=(2.54+Level)/Scale;
    const double CastForward=1.35,CastRight=.108;
    const double FollowCast=CastBlade?Pulse(.508,.621,.66,.93):0.;
    const double PullFree=TakeBlade?Pulse(.054,.54,.54,.89):0.;
    // A low hilt needs a bend through the back. For a high wall strike
    // he stays upright and reaches over the shoulder instead.
    const double HiltHeight=TakeBlade?(BladeGrip.Z-Feet.Z)/Scale:0.;
    const double HighHilt=Ease(.70,1.94,HiltHeight);
    // The passing step starts the blow. Carry the shoulder through the
    // contact, then let the next stride take over the arm swing again.
    const double Coil=Punch?Pulse(.0,.167,.176,.344):0.;
    const double Whip=Punch?Pulse(.18,.455,.531,.895):0.;
    // Carry the shoulder past the fist. The elbow folds close to the
    // ribs as the opposite arm swings out to catch the rotation.
    const double Carry=Punch?Pulse(.414,.593,.64,.89):0.;
    const double Unwind=Punch?Pulse(.622,.803,.837,.999):0.;
    // The breastplate comes upright with the knee, counter-turns over
    // the standing leg, then tips back as the hips drive the boot out.
    // Bring the weight forward again before the kicking foot lands.
    const double ChamberKnee=Teep?Pulse(.093,.348,.619,.88):0.;
    const double LegDrive=Teep?Pulse(.302,.493,.559,.748):0.;
    const double CatchStep=Teep?Pulse(.572,.748,.79,.969):0.;
    const double KickWeight=Teep?Pulse(.013,.266,.715,.993):0.;
    const double Committed=Punch?Pulse(.008,.188,.66,.996):KickWeight;
    // Keep the returning elbow bent as the other arm starts pulling
    // back. Offset the wrist by a few frames so neither arm comes to
    // rest beside the thigh between punches, even at a standstill.
    const double CounterTurn=Ease(-.142,.014,PassTime)-Ease(.014,.109,PassTime);
    const double Fold=Ease(-.148,-.023,PassTime)-Ease(-.023,.107,PassTime);
    const double WristLag=Ease(-.121,.032,PassTime)-Ease(.032,.119,PassTime);
    const double Dip=RisingBlow?Pulse(.038,.238,.321,.535):0.;
    const double RiseOut=RisingBlow?Pulse(.304,.544,.635,.918):0.;
    const double Step=Cycle*Stride;
    const double Run=FMath::Clamp(Pace,0.,1.);
    const double Pump=Run*(1.-Committed);
    const double Relax=CastBlade || TakeBlade?0.:Resting*(1.-Committed);
    const double Inhale=FMath::Sin(1.58*Clock-.2)+.19*FMath::Sin(3.16*Clock+.8);
    const double Settle=FMath::Sin(.891*Clock-1.12);
    // In repose the loaded hip rises. Keep the spine over the planted
    // boot and let that shoulder settle a little below the loose side.
    const double Bank=Side*(7.*Coil-11.*Whip+3.*Unwind-18.*Dip+10.*RiseOut)+3.2*Pump*FMath::Sin(Step+.42)
        +Relax*(-2.2*LeanSide+.63*Settle)-7.*CastDrive-4.*FollowCast+Side*(4.6*ChamberKnee+3.*LegDrive-2.7*CatchStep);
    const double Yaw=Side*((RisingBlow?22.:31.)*Coil-(RisingBlow?31.:51.)*Whip-13.*Carry+8.*Unwind)+12.*Pump*FMath::Cos(Step-.17)
        +48.*ReachBack-42.*CastDrive-19.*PullFree+Relax*(3.+9.*LeanSide+1.7*Settle)
        +Side*(14.*ChamberKnee+4.*LegDrive-13.*CatchStep)+NextSide*13.*CounterTurn;
    const double Bend=FMath::Lerp(12.+12.*Run,22.,CastBlade?1.-At(.678,.993):TakeBlade?At(.0,.29):Committed)
        +4.*Coil+18.*Whip+4.*Carry+18.*Dip-26.*RiseOut
        -27.*ReachBack+7.*CastDrive+12.*FollowCast+(35.-62.*HighHilt)*PullFree+18.*Route.Crouch(Feet)-Relax*(5.+1.4*Inhale)
        -20.*ChamberKnee-22.*LegDrive+8.*CatchStep+6.*Fold;
    const FQuat ChestPose=Twist(Yaw)*Roll(Bank)*Bow(Bend);
    // Let the waist start unwinding while the shoulders are still loaded.
    // The lower spine shares the turn between the pelvis and breastplate.
    const FQuat SpinePose=FQuat::Slerp(Twist(.56*Yaw)*Roll(.76*Bank+4.1*LeanSide*Relax)*Bow(.58*Bend),
        FQuat::Slerp(P.At(Pelvis).GetRotation(),ChestPose,.56),Committed);
    const FQuat OriginalChest=P.At(Chest).GetRotation();
    P.Rotate(Spine,FQuat::Slerp(P.At(Spine).GetRotation(),SpinePose,Weight));
    P.Rotate(Chest,FQuat::Slerp(OriginalChest,ChestPose,Weight));
    P.Rotate(Head,Eyes*Bow((-6.*Whip+8.*PullFree-.8*Inhale*Relax+3.5*LegDrive)*Weight)
        *Roll(-1.9*LeanSide*Relax-2.7*Side*LegDrive));
    P.Rotate(Cape,FQuat::Slerp(Back,Twist(.24*Yaw)*Bow(16.+22.*Run+10.*Whip-5.*Relax+8.*ChamberKnee),Weight));
    P.Rotate(Train,FQuat::Slerp(Tail,Twist(.51*Yaw+Side*(14.*Whip-19.*Carry-17.*LegDrive))
        *Bow(13.+42.*Run+14.*Whip-5.*Relax+11.*ChamberKnee-6.*CatchStep),Weight));

    // A single-hand cast from above the right shoulder. The off hand
    // leaves the pommel early and checks the turn across the chest.
    // Ease into the cocked arm. Speed is still rising at the release
    // marker. Only the empty hand brakes, rolling across the body.
    const double PitchTime=CastBlade?FMath::Clamp((T-.295)/.215,0.,1.):0.;
    const double Extend=CastBlade?FMath::Pow(1.-FMath::Cos(UE_DOUBLE_PI*.5*PitchTime),1.12):0.;
    const double Whistle=FMath::Sin(UE_DOUBLE_PI*Extend);
    const double Open=CastBlade && !Armed?1.-FMath::Square(FMath::Clamp((.678-T)/.168,0.,1.)):0.;
    const double Point=CastBlade?Pulse(.012,.228,.286,.467):0.;
    const double Tuck=CastBlade?Pulse(.267,.49,.578,.822):0.;
    const double Return=CastBlade?At(.687,.985):0.;
    V Handle=ReadyGrip;
    FQuat Weapon=ReadySteel;
    if(CastBlade)
    {
        // Lead with the elbow. Carry the grip over the crown of the
        // pauldron and keep it above shoulder level until the release.
        Handle=FMath::Lerp(ReadyGrip,V(-.565,.47,2.41),CastWeight);
        Handle.Y+=.312*FMath::Sin(UE_DOUBLE_PI*CastWeight);
        const double Height=FMath::Lerp(Handle.Z,ReleaseHeight,Ease(.37,1.,Extend));
        Handle=FMath::Lerp(Handle,V(CastForward,CastRight,Height),Extend);
        Handle.Y+=.035*Whistle;
        Handle.Z=Height+.24*Whistle;
        // Round the back of the wind-up. The fist keeps climbing and
        // turning inward while its forward velocity changes sign.
        Handle+=V(-.019,-.064,.050)*Pulse(.202,.345,.366,.439);
        const FQuat Chamber=Twist(-3.)*Bow(2.)*Roll(83.)*Bow(-90.);
        // Account for the reach of the extended arm before sighting the
        // blade down the line to the player's upper chest.
        const double Range=FMath::Max(1.,V::Dist2D(FirstAim,Feet)-CastForward*Scale);
        const double Pitch=FMath::Clamp(FMath::Atan2(ReleaseHeight*Scale-Grade-1.68,Range)/Deg,-2.,15.);
        const FQuat Loose=Bow(Pitch)*Roll(82.)*Bow(-90.);
        Weapon=FQuat::Slerp(FQuat::Slerp(ReadySteel,Chamber,CastWeight),Loose,Extend);
    }
    if(TakeBlade)
    {
        const V Origin=Body.UnrotateVector(BladeGrip-Feet)/Scale;
        const V Axis=Body.UnrotateVector(BladeTip-BladeGrip).GetSafeNormal();
        const auto FromRock=Body.Inverse()*EmbeddedSteel;
        // Clear the 21 cm bite along its shaft, then carry the pommel
        // outside the leading thigh before bringing the point back up.
        const double Lift=At(.683,1.);
        Handle=FMath::Lerp(Origin-Axis*(.227*At(.55,.703)),ReadyGrip,Lift);
        Handle+=V(.093,.126,.073)*Pulse(.64,.771,.812,1.);
        Weapon=FQuat::Slerp(FromRock,ReadySteel,Lift);
    }

    const V Edge=Weapon.RotateVector(-Up);
    const double PitchDrive=CastBlade?At(.29,.44):0.;
    const V PitchGuide=FMath::Lerp(V(-.62,.335,-.89),V(.05+.15*PitchDrive,
        1.13-.30*PitchDrive,.22-.30*PitchDrive),CastWeight);
    V Offsets[2];
    FQuat Hands[2];
    for(int I=0;I<2;++I)
    {
        const double S=I?-1.:1.;
        const auto& L=Limb[I];
        const bool Striking=Punch && S==Side;
        const double Rotate=Striking?Pulse(.162,.394,.548,.78):0.;
        // Slide the shoulder blade around the ribs without pulling the
        // couter off the elbow. The opposite shoulder drives back.
        const double Retract=Striking?Coil:Whip;
        const V Set(.038+.09*Rotate-.046*Retract+.032*CastDrive-.031*Relax-S*Side*(.03*ChamberKnee+.021*LegDrive),
            -S*(.017-.022*Relax-.012*ChamberKnee),.022+.062*Rotate+.067*ReachBack+Relax*(.012*Inhale-.025-.011*S*LeanSide)
            +(Striking?.028*RiseOut-.102*Dip:0.));
        Bones[L.Arm].SetTranslation(FMath::Lerp(Bones[L.Arm].GetTranslation(),
            Ref.GetRefBonePose()[L.Arm].GetTranslation()+Set*Survey::WorldScale,Weight));
        const FQuat Initial=P.At(L.Hand).GetRotation();
        // Roll the palm under the grip as the elbow overtakes the
        // shoulder, then turn the forearm over for the release.
        FQuat Palm=Roll(-S*68.)*Bow(-45.);
        if(CastBlade && !I)
        {
            const double RollOver=Ease(.68,1.,Extend);
            Palm=Roll(137.+(17.-92.*Level)*RollOver+11.*Pulse(.261,.355,.36,.411)-16.*Pulse(.39,.463,.47,.506))
                *Bow(41.-(96.-18.*Level)*Ease(.33,.99,Extend));
        }
        if(TakeBlade && !I)
        {
            const double TurnOver=Ease(1.18,1.76,HiltHeight);
            const double Clocking=90.+36.*Ease(.51,1.,HiltHeight)+86.*TurnOver;
            Palm=Roll(-Clocking)*Bow(-35.+47.*Ease(1.52,2.07,HiltHeight));
        }
        FQuat Spear=Weapon*Bow(90.)*Palm;
        if(CastBlade && !I && T>.33 && T<.586)
        {
            // Find the actual delivery forearm first. As the shoulder passes
            // the hilt, let the gauntlet roll with its cuff and correct the
            // palm offset in the final reach below.
            const V Trial=Handle-Spear.RotateVector({.012,-.060,-.145});
            P.Reach(L.Arm,L.Elbow,L.Hand,Trial,PitchGuide,Spear,L.Couter);
            const V Line=(P.Point(L.Hand)-P.Point(L.Elbow)).GetSafeNormal();
            const FQuat Align=FQuat::FindBetweenNormals(Spear.RotateVector(-Up),Line);
            Spear=FQuat::Slerp(FQuat::Identity,Align,.85*Pulse(.33,.418,.5,.586))*Spear;
        }
        Hands[I]=FQuat::Slerp(Initial,Spear,CastBlade?CastWeight:Claim);
        Offsets[I]=-Edge*(I?.17:0.)-Hands[I].RotateVector({.012,-S*.060,-.145});
    }
    if(Armed && (CastBlade || TakeBlade))
    {
        for(int Pass=0;Pass<4;++Pass)
        for(int I=0;I<2;++I)
        {
            if(I && (CastBlade?T>.018:T<.78)) continue;
            const auto& L=Limb[I];
            const double RadiusM=(Bones[L.Elbow].GetTranslation().Size()+Bones[L.Hand].GetTranslation().Size())*.01-.012;
            const V Offset=Handle+Offsets[I]-P.Point(L.Arm);
            const double Correct=TakeBlade?At(.55,.67):1.;
            Handle+=(Offset.GetClampedToMaxSize(RadiusM)-Offset)*Correct;
        }
        Blade->SetWorldLocationAndRotation((Feet+Body.RotateVector(Handle*Scale))*Survey::WorldScale,Body*Weapon);
    }

    for(int I=0;I<2;++I)
    {
        const auto& L=Limb[I];
        const double S=I?-1.:1.;
        const bool Striking=Punch && S==Side;
        const double Throw=Striking?Pulse(.119,.329,.603,.858):0.;
        const V Shoulder=P.Point(L.Arm);
        const double Upper=Bones[L.Elbow].GetTranslation().Size()*.01;
        const double Lower=Bones[L.Hand].GetTranslation().Size()*.01+.17;
        // Opposite the advancing thigh, drive the elbow behind the ribs
        // before the fist swings through. The forearm trails the shoulder.
        const double ArmDrive=FMath::Lerp(-S*FMath::Cos(Step+.12),S*Side*(Whip-.87*Coil-.55*Unwind),Committed);
        const double WristDrive=FMath::Lerp(-S*FMath::Cos(Step-.14),S*Side*(Whip-.76*Coil-.32*Unwind),Committed);
        const double Effort=FMath::Lerp(Run,1.,Committed);
        // The arm above the loaded hip hangs outside the tassets. The
        // other elbow stays bent, its gauntlet resting nearer the belt.
        const double Loaded=S*(.81*LeanSide+.19);
        const double Loose=FMath::Sin(1.24*Clock+.81*S);
        double UpperSwing=FMath::Lerp(-7.+Effort*(-11.+52.*ArmDrive),-19.+3.*Loaded+2.6*Loose,Relax);
        double LowerSwing=FMath::Lerp(29.+Effort*(48.+46.*WristDrive),36.-21.*Loaded+3.2*Loose+1.4*Inhale,Relax);
        double Flare=FMath::Lerp(.124+.044*Effort,.236+.034*Loaded,Relax);
        double Inward=FMath::Lerp(.046+.205*Effort*WristDrive,.084-.121*Loaded,Relax);
        const double AcrossBody=S*NextSide;
        UpperSwing=FMath::Lerp(UpperSwing,-11.-23.*AcrossBody,Fold);
        LowerSwing=FMath::Lerp(LowerSwing,82.-19.*AcrossBody,.61*Fold+.39*WristLag);
        Flare+=.092*WristLag;
        Inward+=.095*Fold;
        if(Teep)
        {
            // Sweep the kicking-side arm behind the hip, well outside
            // the rising knee. The opposite hand reaches for balance.
            // Delay the wrist, then reverse into the next running step.
            const bool RearArm=S==Side;
            const double Lag=Pulse(.333,.548,.578,.825);
            const double ReturnArm=Pulse(.689,.881,.902,1.);
            UpperSwing=FMath::Lerp(UpperSwing,RearArm?-26.-41.*Lag+22.*CatchStep:
                28.+11.*LegDrive-42.*CatchStep,KickWeight);
            LowerSwing=FMath::Lerp(LowerSwing,RearArm?61.-58.*Lag+40.*ReturnArm:
                114.-9.*Lag-41.*ReturnArm,KickWeight);
            Flare=FMath::Lerp(Flare,RearArm?.38+.12*LegDrive:.22,KickWeight);
            Inward=FMath::Lerp(Inward,RearArm?-.092:.214+.127*Lag,KickWeight);
        }
        const double Humerus=UpperSwing*Deg,RadiusAngle=LowerSwing*Deg;
        const V Rear=V(FMath::Sin(Humerus),S*Flare,-FMath::Cos(Humerus)).GetSafeNormal();
        const V LowerAim=V(FMath::Sin(RadiusAngle),-S*Inward,-FMath::Cos(RadiusAngle)).GetSafeNormal();
        const V RunningFist=Shoulder+Rear*Upper+LowerAim*Lower;
        V Knuckle=RunningFist;
        double ArcWeight=0.;
        if(Striking && RisingBlow)
        {
            // Tuck the elbow to the flank. Meet the chin on the rising
            // part of the arc and let the knuckles finish above it.
            const double Lift=At(.306,.567);
            const double Over=At(.466,.679);
            ArcWeight=Pulse(.024,.251,.55,.905);
            const V Sweep(.46+.846*At(.214,.479)-.317*Over,
                S*(.434-.406*At(.224,.468)-.113*Over),.82+1.112*Lift);
            Knuckle=FMath::Lerp(RunningFist,Sweep,ArcWeight);
        }
        else if(Striking)
        {
            // Drive off the backswing and take the next stride as the
            // elbow folds. The left climbs and the right comes over.
            const double Enter=At(.025,.256), Swing=At(.213,.567), Withdraw=At(.552,.93);
            ArcWeight=Enter*(1.-Withdraw);
            const double Arc=(98.-143.*Swing)*Deg;
            const V Sweep(.565+.69*FMath::Cos(Arc),S*(.046+.704*FMath::Sin(Arc)),
                1.374+.213*(1.-At(.162,.364))+S*.153*(.73-Swing)+.141*At(.452,.608));
            Knuckle=FMath::Lerp(RunningFist,Sweep,ArcWeight);
            const double TuckIn=Pulse(.562,.72,.76,.94);
            Knuckle+=V(-.091,S*.157,-.057)*TuckIn;
        }
        if(CastBlade && !I)
            Knuckle=FMath::Lerp(V(CastForward+.186*FMath::Sin(UE_DOUBLE_PI*Open)-.364*Open,
                CastRight-.469*Open,ReleaseHeight-.922*Open),RunningFist,Return);
        if(CastBlade && I)
        {
            Knuckle=FMath::Lerp(RunningFist,V(1.042,-.307,1.94),Point);
            Knuckle=FMath::Lerp(Knuckle,V(.568,-.55,1.76),Tuck);
        }

        // Solve to the knuckle as the end of a straight wrist and forearm.
        // This keeps the wrist stacked at impact without straightening
        // the elbow. The hook rolls the glove from thumb in to thumb up.
        const V Axis=(Knuckle-Shoulder).GetSafeNormal();
        // Lead with the elbow on the backswing. Keeping the guide well
        // outside the wrist axis avoids a sudden roll of the couter as
        // the arm sweeps past the shoulder.
        const double Backswing=Striking?Pulse(.12,.239,.253,.395):0.;
        const V PunchGuide=RisingBlow?V(-.56+.33*RiseOut,S*.222,-1.13):
            V(-.185+.244*Throw-Backswing,S*(.11+1.009*Throw+.85*Backswing),-.865+(.53+.105*Carry)*Throw);
        const V Guide=FMath::Lerp(Rear,PunchGuide,
            CastBlade?(I?FMath::Max(Point,Tuck):1.-Return):ArcWeight);
        const V Normal=V::VectorPlaneProject(Guide,Axis).GetSafeNormal();
        const double D=FMath::Clamp(V::Distance(Knuckle,Shoulder),Lower-Upper+.01,Lower+Upper-.029);
        const double Span=(Upper*Upper+D*D-Lower*Lower)/(2.*D);
        const V Joint=Shoulder+Axis*Span+Normal*FMath::Sqrt(FMath::Max(0.,Upper*Upper-Span*Span));
        const V End=Shoulder+Axis*D;
        const V Forearm=(End-Joint).GetSafeNormal();
        const V Turned=RisingBlow?V(.16,S,.16):V(-.06,-S*.18+.58*Open,1.-.32*Open);
        const V Thumb=FMath::Lerp(V(FMath::Cos(RadiusAngle),-S*.15,FMath::Sin(RadiusAngle)),
            Turned,CastBlade?(I?Point:1.-Return):Throw);
        const FQuat Glove=FRotationMatrix::MakeFromZX(-Forearm,Thumb).ToQuat()
            *Twist(-S*(14.+6.*Loaded+3.*Loose)*Relax);
        const V BareWrist=End-Forearm*.17;
        const double Hold=CastBlade?(I?1.-At(.002,.106):FMath::Square(1.-Open)):
            TakeBlade?(I?At(.548,.858):At(.127,.548)):0.;
        const double Blend=CastBlade || TakeBlade?1.:Weight;
        const V Goal=FMath::Lerp(P.Point(L.Hand),FMath::Lerp(BareWrist,Handle+Offsets[I],Hold),Blend);
        const FQuat Pose=FQuat::Slerp(P.At(L.Hand).GetRotation(),FQuat::Slerp(Glove,Hands[I],Hold),Blend);
        const V ElbowGuide=CastBlade && !I?PitchGuide:V(-.45,S*.49,-.77);
        const V Pole=FMath::Lerp(Guide,ElbowGuide,Hold);
        P.Reach(L.Arm,L.Elbow,L.Hand,Goal,Pole,Pose,L.Couter);
        const double Spread=CastBlade?(I?Point:Pulse(.494,.559,.674,.901)):TakeBlade?Pulse(.09,.332,.406,.572):0.;
        const double Curl=FMath::Lerp(73.+7.*Throw-19.*Hold-47.*Spread,34.-6.*Loaded+3.*Loose,Relax)
            -KickWeight*(S==Side?23.:14.);
        Bones[L.Fingers].SetRotation(Roll(-S*Curl));
    }
}
