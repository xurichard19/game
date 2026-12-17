#include "Chambers.h"
#include "VaultedRoom.h"
#include "WyndFire.h"

namespace BlackKeep
{
    // X measures distance into the castle. Y measures distance from the
    // throne room centreline, positive on both sides of this plan. Reflect
    // the plan and the facing of each fitting without mirroring the mesh.
    struct FPrivateWing
    {
        using V=FVector;
        using C=FLinearColor;
        FVaultedRoom& R;
        double S;

        V At(double X,double Y,double Z=0.) const { return {X,S*Y,Z}; }

        void Place(const TCHAR* Name,double X,double Y,double Angle=0.,V Size=V::OneVector,double Z=0.)
        {
            R.Kit.Add(FName(*FString::Printf(TEXT("ValePrivy%s"),Name)),At(X,Y,Z),Angle*S,Size);
        }

        // One obstruction per furnishing. Lower the boxes slightly on
        // stools and chairs so the arm rests and overhangs remain clear.
        void Solid(const TCHAR* Name,double X,double Y,double Angle,V Size,V Scale=V::OneVector)
        {
            Place(Name,X,Y,Angle,Scale);
            Size*=Scale;
            R.Block(At(X,Y,.5*Size.Z),Size,{0.,Angle*S,0.});
        }

        void Deck(double X0,double X1,double Y0,double Y1,int N,int M)
        {
            const V Centre=At((X0+X1)*.5,(Y0+Y1)*.5);
            R.Block(Centre-V(0.,0.,.174),{X1-X0,Y1-Y0,.348});
            R.Block(Centre+V(0.,0.,7.45),{X1-X0,Y1-Y0,.4});
            const double W=(X1-X0)/N,D=(Y1-Y0)/M;
            for(int I=0;I<N;++I)
            for(int J=0;J<M;++J)
                Place(TEXT("Tile"),X0+(I+.5)*W,Y0+(J+.5)*D,180.*((I+J)%2),{W/6.,D/6.,1.});
        }

        // The same door span trims the oakwork and ends the wall box.
        // Across is a wall running along X, at fixed distance Y.
        void Wall(bool Across,double Station,double A,double B)
        {
            if(B<=A) return;
            const int Count=FMath::Max(1,FMath::RoundToInt((B-A)/3.));
            const double D=(B-A)/Count;
            for(int I=0;I<Count;++I)
            {
                const double U=A+(I+.5)*D;
                Place(TEXT("Wall"),Across?U:Station,Across?Station:U,Across?90.:0.,{1.,D/3.,1.});
            }
            const double Mid=(A+B)*.5;
            R.Block(At(Across?Mid:Station,Across?Station:Mid,3.69),
                Across?V(B-A,.837,7.4):V(.837,B-A,7.4));
        }

        void Door(bool Across,double Station,double A,double B,double U,double Half=1.3)
        {
            Wall(Across,Station,A,U-Half);
            Wall(Across,Station,U+Half,B);
            Place(TEXT("Gate"),Across?U:Station,Across?Station:U,Across?90.:0.,{1.,Half/1.3,1.});
            R.Block(At(Across?U:Station,Across?Station:U,5.54),
                  Across?V(Half*2.,.69,3.94):V(.69,Half*2.,3.94));
        }

        void Window(double X,double Y,double Angle,float Flux)
        {
            Place(TEXT("Window"),X,Y,Angle);
            const V Axis=FRotator(0.,S*Angle,0.).Vector();
            R.Window(At(X,Y,3.56)+Axis*.913,At(X,Y,.79)+Axis*5.54,2.19f,3.81f,
                     FVaultedRoom::Pale,Flux,10.2f);
        }

        void Lamp(double X,double Y,float Light)
        {
            Place(TEXT("Lamp"),X,Y);
            R.Flame(At(X,Y,3.81),Light,6.78f);
            R.Window(At(X,Y,3.47),At(X,Y,.21),2.17f,2.17f,
                C(.99f,.621f,.29f),Light*.68f,6.3f);
        }

        // The centre of the cloth is offset from its hinged bracket.
        // Place the sewn badge on the bay axis even on the opposite wing.
        void Hanging(double X,double Y,double Angle,double Size=.693)
        {
            const V Offset=FRotator(0.,S*Angle-90.,0.).Vector()*(2.41*Size);
            R.Kit.Add(TEXT("ValeSeatStandard"),At(X,Y,6.084)-Offset,S*Angle,V(Size));
        }

        void Shield(double X,double Y,double Angle)
        {
            R.Kit.Add(TEXT("ValeSeatCrest"),At(X,Y,4.03),Angle*S,V(.931));
        }

        void Hearth(double X,double Y,double Angle)
        {
            Place(TEXT("Fire"),X,Y,Angle);
            const FRotator Facing(0.,S*Angle,0.);
            const V Axis=Facing.Vector();
            R.Block(At(X,Y,1.17)-Axis*.984,{1.72,3.61,2.36},Facing);
            auto* Firelight=R.Flame(At(X,Y,.836)-Axis*1.421,115.f,6.17f,{1.f,.322f,.083f});
            Wynd::LightFire(R.Owner,At(X,Y,.072)-Axis*.36,Angle*S,Firelight,
                            {1.116,1.71,1.863},float(X*.771+S*Y*.148),false);
            R.Window(At(X,Y,1.036)-Axis*1.59,At(X,Y,1.39)-Axis*4.1,
                     1.915f,1.08f,{1.f,.359f,.114f},132.f,5.79f);
        }

        void Shell()
        {
            Deck(1.,47.2,19.2,31.,8,2);
            Deck(4.,39.,31.,37.,6,1);
            Door(true,19.2,1.,47.2,39.,1.8);
            Wall(false,1.,19.2,31.);
            Wall(false,47.2,19.2,31.);
            Wall(false,4.,31.,37.);
            Wall(false,39.,31.,37.);
            Wall(true,37.,4.,39.);
            Door(true,31.,1.,4.,2.8,1.2);
            Door(true,31.,39.,47.2,44.4,1.2);

            // The outer rooms are linked by a continuous cross aisle.
            // On the east the family oratory can also be entered directly
            // from the state bedchamber, away from the public approach.
            for(double X:{11.,22.,33.})
            {
                Door(false,X,19.2,31.,23.);
                if(S>0. && X==22.) Door(false,X,31.,37.,34.,1.079);
                else Wall(false,X,31.,37.);
            }
            Door(true,31.,4.,11.,7.5,1.127);
            Door(true,31.,11.,22.,16.5,1.558);
            Door(true,31.,22.,33.,27.5,1.379);
            Door(true,31.,33.,39.,36.,1.093);
            for(double Y:{20.82,28.93})
            {
                Place(TEXT("Beam"),6.,Y,0.,{10./11.,1.,1.});
                Place(TEXT("Beam"),16.5,Y);
                Place(TEXT("Beam"),27.5,Y);
                Place(TEXT("Beam"),40.1,Y,0.,{14.2/11.,1.,1.});
            }
            for(double X:{7.5,16.5,27.5,36.}) Window(X,37.,-90.,X==27.5?248.f:146.f);
            Window(1.,25.5,0.,177.f);
            Window(6.15,19.2,90.,202.f);
            Window(16.5,19.2,90.,193.f);
            Window(27.5,19.2,90.,211.f);
            Window(44.,19.2,90.,248.f);
            R.Window(At(39.,22.67,4.2),At(39.,17.4,1.13),2.36f,3.1f,
                     FVaultedRoom::Wax,138.f,7.39f);
            Lamp(40.1,25.6,194.f);
            Lamp(27.5,25.1,163.f);
            Lamp(16.5,25.1,158.f);
            Lamp(6.32,25.2,148.f);
            Lamp(36.,33.54,96.f);
            Place(TEXT("Hart"),13.5,19.2,90.,{1.,.827,1.});
            Place(TEXT("Hart"),30.56,19.2,90.,{1.,.829,1.});
            Place(TEXT("Hart"),33.,26.92,0.);
            Place(TEXT("Hart"),24.15,31.,-90.,{1.,.916,1.});
            Place(TEXT("Hart"),19.91,31.,-90.,{1.,.801,1.});
            Place(TEXT("Hart"),8.99,19.2,90.,{1.,.732,1.});
        }

        void Chair(double X,double Y,double Angle)
        {
            Solid(TEXT("Chair"),X,Y,Angle,{.621,.672,1.052});
        }
        void Chest(double X,double Y,double Angle=0.)
        {
            Solid(TEXT("Coffer"),X,Y,Angle,{1.014,.545,.553},{1.26,1.139,1.124});
        }
        void Press(double X,double Y,double Angle)
        {
            Solid(TEXT("Cabinet"),X,Y,Angle,{.967,2.473,2.468});
        }
        void Shelf(double X,double Y,double Angle)
        {
            Solid(TEXT("Shelf"),X,Y,Angle,{.644,2.437,2.739});
        }
        void Mat(double X,double Y,double Angle,double Width,double Depth)
        {
            R.Kit.Add(TEXT("ValeRoomRug"),At(X,Y),Angle*S,{Width/2.4,Depth/1.38,1.});
        }
        void Damask(double X,double Y,double Length,double Width)
        {
            // Hall runners are authored from their near end, unlike the rugs.
            R.Kit.Add(TEXT("ValeSeatRunner"),At(X,Y-.5*Length),90.*S,{Length/6.,Width/3.64,1.});
        }
        void Wraps(double X,double Y)
        {
            R.Kit.Add(TEXT("ValePegRail"),At(X,Y-.351,.114),S>0.?0.:180.);
        }
        void Table(const TCHAR* Type,double X,double Y,double Angle)
        {
            Solid(Type,X,Y,Angle,{2.703,1.19,.853});
            const V Axis=FRotator(0.,S*Angle,0.).Vector();
            const bool Meal=FCString::Strcmp(Type,TEXT("Supper"))==0;
            R.Flame(At(X,Y,1.65)+Axis*(Meal?.31:1.051),Meal?62.f:44.f,3.88f);
        }
        void Basin(double X,double Y,double Angle)
        {
            Solid(TEXT("Font"),X,Y,Angle,{1.652,.803,.856});
            R.Flame(At(X,Y,1.258),26.f,2.57f);
        }
        void Bed(double X,double Y,double Angle,bool State)
        {
            Solid(State?TEXT("Bed"):TEXT("Blue"),X,Y,Angle,{2.776,2.273,3.26},
                  State?V(1.):V(.913,.822,.911));
            const V Axis=FRotator(0.,S*Angle,0.).Vector();
            R.Window(At(X,Y,2.288)-Axis*2.434+FVector::CrossProduct(Axis,{0.,0.,.76}),
                     At(X,Y,1.018),1.63f,1.43f,{.95f,.73f,.52f},41.f,4.66f);
        }

        void East()
        {
            // Solar. The game is almost over. An empty cup stands beside
            // one king and all the ivory pawns have been lined up off-board.
            Hearth(46.94,24.61,0.);
            Place(TEXT("Rug"),39.16,26.09,0.,{1.12,1.29,1.});
            Table(TEXT("Chess"),39.16,26.09,0.);
            Chair(37.288,26.16,185.);
            Chair(41.159,26.33,18.);
            Chair(42.913,21.09,-58.);
            Chest(42.682,29.971);
            Hanging(41.,30.487,90.);
            Shield(35.264,19.439,-90.);
            Press(34.059,26.723,0.);
            Basin(35.417,20.34,180.);
            R.Shaft(At(44.,20.34,5.72),At(38.5,26.04,.15),217.f,8.8f,FVaultedRoom::Pale);
            // Robing closet. The chest is packed and the wardrobe is open.
            Press(37.925,33.852,180.);
            Chest(34.826,35.87);
            Basin(34.197,33.001,90.);
            Mat(36.08,33.84,87.,3.46,1.78);
            R.Kit.Add(TEXT("ValePegRail"),At(33.351,35.374,.114),90.);

            // Privy council. The same wax stamp appears in the counting room.
            Place(TEXT("Rug"),25.382,26.969,90.,{1.023,1.073,1.});
            Table(TEXT("Seal"),25.382,26.969,90.);
            Chair(26.46,26.924,2.);
            Chair(24.328,27.319,174.);
            Shelf(31.99,26.211,180.);
            Shelf(31.99,28.799,180.);
            Chest(24.184,20.264,180.);
            Basin(30.874,20.192,180.);
            // Oratory, facing the light over the shelf. Leave the centre
            // open and the way from the lord's bed to the first pew clear.
            Damask(27.53,33.156,3.45,2.071);
            Solid(TEXT("Altar"),27.5,35.47,90.,{1.426,5.214,1.169});
            for(double X:{25.334,29.666})
            {
                Solid(TEXT("Pew"),X,32.587,90.,{.772,2.429,1.087});
                R.Flame(At(X,35.181,1.791),77.f,4.91f);
            }
            R.Shaft(At(27.53,36.03,5.186),At(26.182,31.95,.107),242.f,12.f,FVaultedRoom::Pale);
            Hanging(24.246,36.459,90.,.629);
            Hanging(30.754,36.459,90.,.629);
            R.Window(At(27.51,32.722,2.49),At(27.5,35.62,1.129),
                     2.96f,1.57f,FVaultedRoom::Wax,86.f,5.09f);
            Place(TEXT("Hart"),33.,34.,180.);

            // Inner chamber and the state bed. The fireplace is close to
            // the tester. The second way to the oratory passes its foot.
            Damask(14.132,26.96,4.96,3.73);
            Table(TEXT("Supper"),14.132,26.96,90.);
            Chair(14.214,25.178,-87.);
            Chair(14.071,28.934,104.);
            Hanging(11.519,26.883,180.);
            Press(20.939,27.107,180.);
            Chair(19.471,25.85,-37.);
            Chest(19.648,20.307,180.);
            Basin(18.977,29.986,0.);
            Place(TEXT("Rug"),16.128,33.82,0.,{1.158,.926,1.});
            Bed(16.952,34.942,90.,true);
            Chest(16.66,32.944);
            Hearth(11.339,34.037,180.);
            Basin(20.105,35.967,0.);
            Chair(19.806,32.28,-34.);
            Place(TEXT("Hart"),13.734,37.,-90.,{1.,.809,1.});

            // A guest's own room, with supper laid out beyond the screen.
            Place(TEXT("Rug"),7.381,26.096,2.7,{.979,.982,1.});
            Table(TEXT("Supper"),7.381,26.096,180.);
            Chair(5.498,26.073,184.);
            Chair(9.192,26.102,11.);
            Shield(10.749,26.88,0.);
            Chest(5.024,29.803);
            Basin(8.727,20.284,180.);
            Bed(7.354,35.008,90.,false);
            Press(9.946,33.937,180.);
            Mat(7.45,32.93,-3.,3.07,1.63);
            Wraps(5.223,37.);
            Chest(5.394,33.379,-90.);
            R.Flame(At(8.846,33.77,2.54),54.f,4.12f);
        }

        void West()
        {
            // Receipts, rent rolls and a visitor's chair. The clerk's
            // table looks straight down the approach from the throne.
            Hearth(46.94,24.547,0.);
            Place(TEXT("Rug"),39.218,26.448,0.,{1.179,1.17,1.});
            Table(TEXT("Seal"),39.218,26.448,0.);
            Chair(38.876,27.574,86.);
            Chair(39.831,25.178,-79.);
            Chest(37.502,29.96);
            Chest(40.989,29.876,11.);
            Hanging(41.,30.477,90.,.788);
            Shield(35.109,19.448,-90.);
            Shelf(34.025,26.208,0.);
            Shelf(34.025,28.837,0.);
            Press(35.456,20.286,90.);
            Chair(42.659,28.108,42.);
            // Charter closet between two banks of chained books.
            Shelf(33.91,33.,0.);
            Shelf(33.91,35.643,0.);
            Shelf(38.066,33.,180.);
            Shelf(38.066,35.643,180.);
            Chest(36.02,35.958);
            Mat(35.97,33.853,89.,3.75,1.96);

            // Family library. The more private press repeats the bindings,
            // but a chain fastens the open register to its reading desk.
            for(double Y:{26.167,28.826})
            {
                Shelf(22.951,Y,0.);
                Shelf(32.034,Y,180.);
            }
            Place(TEXT("Rug"),25.914,26.938,90.,{.976,.871,1.});
            // Only the inner desk keeps the cancelled register under chain.
            Table(TEXT("Seal"),25.472,26.939,90.);
            Chair(26.562,27.229,4.);
            Chair(29.684,25.78,-42.);
            Chair(29.937,28.169,42.);
            Chest(24.06,20.227,180.);
            Chest(30.593,20.253,180.);
            for(double X:{24.207,30.793})
            {
                Shelf(X,36.061,-90.);
                Shield(X,36.753,90.);
            }
            Hanging(30.755,30.492,90.,.625);
            Shelf(22.934,33.288,0.);
            Shelf(32.058,33.288,180.);
            Damask(27.48,34.122,4.479,3.987);
            Table(TEXT("Record"),27.476,34.454,180.);
            Chair(27.704,35.634,96.);
            R.Window(At(27.448,32.47,2.365),At(27.479,34.475,.691),
                   1.981f,1.374f,{.46f,.598f,.76f},77.f,5.1f);
            R.Shaft(At(27.519,36.101,5.549),At(27.467,33.417,.17),158.f,9.5f,FVaultedRoom::Pale);

            // The family's second lodging. A private washing room has
            // hot linen, a bath board and a scattering of rose petals.
            Place(TEXT("Rug"),14.203,26.872,90.,{1.046,1.053,1.});
            Bed(13.009,26.984,180.,false);
            Chest(14.935,27.046,90.);
            Hearth(21.676,26.993,0.);
            Chair(18.591,27.607,162.);
            Basin(13.299,20.327,180.);
            Press(19.545,20.273,90.);
            Solid(TEXT("Bath"),16.507,34.388,0.,{2.363,1.418,.781});
            Mat(16.513,33.027,-2.,2.849,1.219);
            Wraps(19.114,37.);
            Press(12.064,33.826,0.);
            Basin(18.906,35.896,0.);
            Chest(13.753,35.987);
            Chair(19.174,33.472,-44.);
            Place(TEXT("Hart"),22.,34.,180.);
            Shield(13.473,36.749,90.);
            R.Window(At(17.396,32.374,3.43),At(16.45,34.41,.51),
                   2.075f,1.22f,FVaultedRoom::Wax,98.f,5.7f);

            // A travelling guest leaves a locked coffer below the bed.
            Mat(7.641,25.018,3.,3.77,1.423);
            Wraps(9.623,31.);
            Bed(9.038,26.93,0.,false);
            Chest(7.127,26.783,-90.);
            Chair(5.496,25.101,-137.);
            Basin(5.277,29.91,0.);
            Chest(8.82,20.297,180.);
            Place(TEXT("Rug"),7.554,34.064,-2.,{.837,.847,1.});
            Table(TEXT("Seal"),7.476,34.395,180.);
            Chair(7.552,35.537,74.);
            Shelf(4.917,33.415,0.);
            R.Window(At(7.643,32.047,2.47),At(7.563,34.23,.73),
                   1.68f,1.24f,FVaultedRoom::Wax,62.f,4.71f);
        }
    };

    void Chambers(FVaultedRoom& Room)
    {
        FPrivateWing East{Room,1.},West{Room,-1.};
        East.Shell();
        East.East();
        West.Shell();
        West.West();
    }
}
