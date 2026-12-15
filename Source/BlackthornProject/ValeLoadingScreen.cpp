#include "ValeLoadingScreen.h"
#include "Brushes/SlateDynamicImageBrush.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "MoviePlayer.h"
#include "Rendering/SlateRenderer.h"
#include "Widgets/Colors/SSimpleGradient.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Images/SThrobber.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
class SValeArrival : public SCompoundWidget
{
public:
    SLATE_BEGIN_ARGS(SValeArrival) {}
    SLATE_END_ARGS()

    void Construct(const FArguments&)
    {
        const FName Path(*(FPaths::ProjectDir() / TEXT("docs/design/concepts/MarketBridge.png")));
        const FIntPoint Size = FSlateApplication::Get().GetRenderer()->GenerateDynamicImageResource(Path);
        if (Size.X > 0 && Size.Y > 0)
            Painting = MakeShared<FSlateDynamicImageBrush>(Path, FVector2D(Size));
        else
            UE_LOG(LogTemp, Warning, TEXT("Could not load opening painting %s"), *Path.ToString());

        const FLinearColor Gold(0.85f, 0.62f, 0.33f);
        FSlateFontInfo Title = FCoreStyle::GetDefaultFontStyle("Light", 36);
        Title.LetterSpacing = 120;
        FSlateFontInfo Caption = FCoreStyle::GetDefaultFontStyle("Bold", 10);
        Caption.LetterSpacing = 240;
        ChildSlot
        [
            SNew(SOverlay).Clipping(EWidgetClipping::ClipToBounds)
            + SOverlay::Slot()
            [
                SNew(SScaleBox).Stretch(EStretch::ScaleToFill)
                [
                    SNew(SImage).Image(Painting ? Painting.Get() : FCoreStyle::Get().GetBrush("WhiteBrush"))
                    .ColorAndOpacity(Painting ? FLinearColor::White : FLinearColor::Black)
                ]
            ]
            + SOverlay::Slot()
            [
                SNew(SSimpleGradient).Orientation(Orient_Horizontal)
                .StartColor(FLinearColor::Transparent).EndColor(FLinearColor(0,0,0,0.91f))
            ]
            + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(12,0,12,42)
            [
                SNew(SScaleBox).Stretch(EStretch::ScaleToFit).StretchDirection(EStretchDirection::DownOnly)
                [
                    SNew(SVerticalBox)
                    + SVerticalBox::Slot().AutoHeight()
                    [
                        SNew(STextBlock).Text(INVTEXT("GREYWATER VALE")).Font(Title)
                        .ColorAndOpacity(FLinearColor(0.95f,0.88f,0.74f))
                    ]
                    + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0,12,0,0)
                    [
                        SNew(SHorizontalBox)
                        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
                        [ SNew(STextBlock).Text(INVTEXT("LOADING")).Font(Caption).ColorAndOpacity(Gold) ]
                        + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(8,0,0,0)
                        [ SNew(SThrobber).Animate(SThrobber::Opacity) ]
                    ]
                ]
            ]
        ];
    }

private:
    TSharedPtr<FSlateDynamicImageBrush> Painting;
};
}

FValeLoadingScreen::FValeLoadingScreen(UWorld& World)
{
    if (!FApp::CanEverRender() || !FSlateApplication::IsInitialized() ||
        FSlateApplication::Get().IsRenderingOffScreen() || FParse::Param(FCommandLine::Get(), TEXT("NoLoadingScreen")))
        return;

    if (IsMoviePlayerEnabled() && GetMoviePlayer()->IsInitialized())
    {
        if (GetMoviePlayer()->IsMovieCurrentlyPlaying()) return;
        FLoadingScreenAttributes Screen;
        Screen.WidgetLoadingScreen = SNew(SValeArrival);
        GetMoviePlayer()->SetupLoadingScreen(Screen);
        bPlaying = GetMoviePlayer()->PlayMovie();
        UE_LOG(LogTemp, Display, TEXT("VALE_OPENING playing=%d"), bPlaying);
        if (bPlaying) return;
    }

    // PIE has no movie thread. Present a still frame before blocking the game thread.
    Viewport = World.GetGameViewport();
    if (Viewport.IsValid())
    {
        if (TSharedPtr<SWindow> Window = Viewport->GetWindow())
        {
            Overlay = SNew(SValeArrival);
            Viewport->AddViewportWidgetContent(Overlay.ToSharedRef(), 1000);
            FSlateApplication::Get().ForceRedrawWindow(Window.ToSharedRef());
        }
    }
}

FValeLoadingScreen::~FValeLoadingScreen()
{
    if (bPlaying) GetMoviePlayer()->WaitForMovieToFinish();
    if (Overlay && Viewport.IsValid()) Viewport->RemoveViewportWidgetContent(Overlay.ToSharedRef());
}
