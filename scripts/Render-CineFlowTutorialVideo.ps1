<#
.SYNOPSIS
    Programmatic 30fps Motion Graphics & Audio Mastering Renderer for CineFlow AI Studio Tutorial Video.
    Generates:
    1. cineflow_cover_9x16.png (1080x1920 with 1080x1080 Safe-Square Center Y: 420..1500)
    2. cineflow_poster_4x5.png (1080x1350 4:5 Social Marketing Poster)
    3. cineflow_how_to_use_video.mp4 (1080x1920, 30fps, 15.0s H.264 + -14.0 LUFS Stereo AAC)
    4. cineflow_how_to_use_video.srt (RTL Arabic Subtitles)
#>

param(
    [string]$OutputDir = (Join-Path (Split-Path -Parent $PSScriptRoot) "examples")
)

$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing

if (-not (Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Path $OutputDir -Force | Out-Null
}

$coverPath  = Join-Path $OutputDir "cineflow_cover_9x16.png"
$posterPath = Join-Path $OutputDir "cineflow_poster_4x5.png"
$videoPath  = Join-Path $OutputDir "cineflow_how_to_use_video.mp4"
$srtPath    = Join-Path $OutputDir "cineflow_how_to_use_video.srt"
$rawAudio   = Join-Path $OutputDir "_temp_music.wav"
$normAudio  = Join-Path $OutputDir "_temp_music_loudnorm.wav"

function New-RectF {
    param([float]$X, [float]$Y, [float]$W, [float]$H)
    return New-Object System.Drawing.RectangleF($X, $Y, $W, $H)
}

function New-RoundedRectPath {
    param([float]$X, [float]$Y, [float]$W, [float]$H, [float]$Radius)
    $path = New-Object System.Drawing.Drawing2D.GraphicsPath
    $d = $Radius * 2.0
    if ($d -gt $W) { $d = $W }
    if ($d -gt $H) { $d = $H }
    $path.AddArc($X, $Y, $d, $d, 180, 90)
    $path.AddArc($X + $W - $d, $Y, $d, $d, 270, 90)
    $path.AddArc($X + $W - $d, $Y + $H - $d, $d, $d, 0, 90)
    $path.AddArc($X, $Y + $H - $d, $d, $d, 90, 90)
    $path.CloseFigure()
    return $path
}

function Draw-RoundedBox {
    param(
        [System.Drawing.Graphics]$G,
        [float]$X, [float]$Y, [float]$W, [float]$H, [float]$Radius,
        [System.Drawing.Color]$FillColor,
        [System.Drawing.Color]$BorderColor,
        [float]$BorderWidth = 2.0
    )
    $path = New-RoundedRectPath -X $X -Y $Y -W $W -H $H -Radius $Radius
    $brush = New-Object System.Drawing.SolidBrush($FillColor)
    $G.FillPath($brush, $path)
    $brush.Dispose()
    if ($BorderWidth -gt 0) {
        $pen = New-Object System.Drawing.Pen($BorderColor, $BorderWidth)
        $G.DrawPath($pen, $path)
        $pen.Dispose()
    }
    $path.Dispose()
}

$sfCenterRTL = New-Object System.Drawing.StringFormat
$sfCenterRTL.Alignment = [System.Drawing.StringAlignment]::Center
$sfCenterRTL.LineAlignment = [System.Drawing.StringAlignment]::Center
$sfCenterRTL.FormatFlags = [System.Drawing.StringFormatFlags]::DirectionRightToLeft

$sfRightRTL = New-Object System.Drawing.StringFormat
$sfRightRTL.Alignment = [System.Drawing.StringAlignment]::Near
$sfRightRTL.LineAlignment = [System.Drawing.StringAlignment]::Center
$sfRightRTL.FormatFlags = [System.Drawing.StringFormatFlags]::DirectionRightToLeft

$sfCenterLTR = New-Object System.Drawing.StringFormat
$sfCenterLTR.Alignment = [System.Drawing.StringAlignment]::Center
$sfCenterLTR.LineAlignment = [System.Drawing.StringAlignment]::Center

$fontFamily = "Tahoma"
try {
    $testFont = New-Object System.Drawing.Font("Segoe UI", 12)
    $fontFamily = "Segoe UI"
    $testFont.Dispose()
} catch {}

$fontTitle    = New-Object System.Drawing.Font($fontFamily, 33, [System.Drawing.FontStyle]::Bold)
$fontHero     = New-Object System.Drawing.Font($fontFamily, 42, [System.Drawing.FontStyle]::Bold)
$fontSub      = New-Object System.Drawing.Font($fontFamily, 24, [System.Drawing.FontStyle]::Bold)
$fontCardH    = New-Object System.Drawing.Font($fontFamily, 23, [System.Drawing.FontStyle]::Bold)
$fontCardB    = New-Object System.Drawing.Font($fontFamily, 18, [System.Drawing.FontStyle]::Regular)
$fontBadge    = New-Object System.Drawing.Font($fontFamily, 18, [System.Drawing.FontStyle]::Bold)
$fontHud      = New-Object System.Drawing.Font("Consolas", 16, [System.Drawing.FontStyle]::Bold)
$fontCaption  = New-Object System.Drawing.Font($fontFamily, 24, [System.Drawing.FontStyle]::Bold)

$cBgTop       = [System.Drawing.Color]::FromArgb(255, 8, 12, 24)
$cBgBot       = [System.Drawing.Color]::FromArgb(255, 18, 27, 48)
$cGold        = [System.Drawing.Color]::FromArgb(255, 255, 214, 10)
$cCyan        = [System.Drawing.Color]::FromArgb(255, 56, 189, 248)
$cGreen       = [System.Drawing.Color]::FromArgb(255, 52, 211, 153)
$cWhite       = [System.Drawing.Color]::FromArgb(255, 248, 250, 252)
$cMuted       = [System.Drawing.Color]::FromArgb(255, 165, 180, 205)
$cCardBg      = [System.Drawing.Color]::FromArgb(225, 17, 25, 44)
$cCardBgHi    = [System.Drawing.Color]::FromArgb(240, 26, 38, 66)
$cCardBorder  = [System.Drawing.Color]::FromArgb(140, 255, 214, 10)
$cCyanBorder  = [System.Drawing.Color]::FromArgb(150, 56, 189, 248)

function Draw-StudioBackground {
    param([System.Drawing.Graphics]$G, [int]$W, [int]$H, [double]$TimeSec)
    $rect = New-Object System.Drawing.Rectangle(0, 0, $W, $H)
    $grad = New-Object System.Drawing.Drawing2D.LinearGradientBrush($rect, $cBgTop, $cBgBot, 90.0)
    $G.FillRectangle($grad, $rect)
    $grad.Dispose()

    $gridPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(18, 255, 214, 10), 1.0)
    $offset = [int](($TimeSec * 28.0) % 90)
    for ($x = 0; $x -lt $W; $x += 90) {
        $G.DrawLine($gridPen, $x, 0, $x, $H)
    }
    for ($y = $offset; $y -lt $H; $y += 90) {
        $G.DrawLine($gridPen, 0, $y, $W, $y)
    }
    $gridPen.Dispose()

    $orb1X = [float](540.0 + [Math]::Sin($TimeSec * 1.4) * 140.0)
    $orb1Y = [float](560.0 + [Math]::Cos($TimeSec * 1.1) * 90.0)
    for ($r = 360; $r -ge 60; $r -= 60) {
        $alpha = [int](14 - ($r / 35))
        if ($alpha -lt 2) { $alpha = 2 }
        $bOrb = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb($alpha, 255, 214, 10))
        $G.FillEllipse($bOrb, [float]($orb1X - $r), [float]($orb1Y - $r), [float]($r * 2), [float]($r * 2))
        $bOrb.Dispose()
    }

    $orb2X = [float](540.0 - [Math]::Cos($TimeSec * 1.2) * 160.0)
    $orb2Y = [float](1280.0 + [Math]::Sin($TimeSec * 1.5) * 80.0)
    for ($r = 320; $r -ge 60; $r -= 60) {
        $alpha = [int](12 - ($r / 35))
        if ($alpha -lt 2) { $alpha = 2 }
        $bOrb2 = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb($alpha, 56, 189, 248))
        $G.FillEllipse($bOrb2, [float]($orb2X - $r), [float]($orb2Y - $r), [float]($r * 2), [float]($r * 2))
        $bOrb2.Dispose()
    }
}

function Draw-CoverFrame {
    param([System.Drawing.Graphics]$G, [int]$W, [int]$H)
    Draw-StudioBackground -G $G -W $W -H $H -TimeSec 0.0

    # Safe-Square 1080x1080 Center Guide Box (Y: 420..1500)
    Draw-RoundedBox -G $G -X 54 -Y 430 -W 972 -H 1060 -Radius 36 -FillColor ([System.Drawing.Color]::FromArgb(220, 14, 21, 38)) -BorderColor $cGold -BorderWidth 3.0

    Draw-RoundedBox -G $G -X 200 -Y 462 -W 680 -H 58 -Radius 29 -FillColor ([System.Drawing.Color]::FromArgb(45, 255, 214, 10)) -BorderColor $cGold -BorderWidth 2.0
    $bGold = New-Object System.Drawing.SolidBrush($cGold)
    $bWhite = New-Object System.Drawing.SolidBrush($cWhite)
    $bMuted = New-Object System.Drawing.SolidBrush($cMuted)
    $bDark  = New-Object System.Drawing.SolidBrush($cBgTop)

    $G.DrawString("CINEFLOW AI STUDIO • استوديو سينما فلو الذكي", $fontBadge, $bGold, (New-RectF 200 462 680 58), $sfCenterRTL)

    $G.DrawString("كـيـف تـصـنـع فـيـديـو", $fontHero, $bWhite, (New-RectF 90 538 900 88), $sfCenterRTL)
    Draw-RoundedBox -G $G -X 110 -Y 638 -W 860 -H 96 -Radius 24 -FillColor $cGold -BorderColor $cWhite -BorderWidth 2.0
    $G.DrawString("ســيــنــمــائــي مــتــكــامــل؟", $fontHero, $bDark, (New-RectF 110 638 860 96), $sfCenterRTL)

    $G.DrawString("الدليل العملي الشامل من الفكرة إلى المونتاج والنشر", $fontSub, $bMuted, (New-RectF 90 752 900 58), $sfCenterRTL)

    $steps = @(
        @{ Num = "01"; Title = "اكتب فكرتك أو أرسل مقطعك أو فيديو مرجعي"; Sub = "توجيه ذكي تلقائي إلى 12 مسار إنتاج ومونتاج" },
        @{ Num = "02"; Title = "توليد السكربت والبرومبت الخماسي القياسي"; Sub = "Google Flow • Veo 3.1 • Seedance 2.0 • 180+ Macros" },
        @{ Num = "03"; Title = "مونتاج برمجي وموشن جرافيك 60 إطار/ثانية"; Sub = "Remotion & HyperFrames • كشيدة عربية • -14 LUFS" },
        @{ Num = "04"; Title = "حوكمة الجودة + الغلاف الآمن + حقيبة النشر"; Sub = "فحص خطر الشرائح • بوستر 4:5 • كاروسيل 7 شرائح" }
    )

    $yPos = 835
    foreach ($st in $steps) {
        Draw-RoundedBox -G $G -X 95 -Y $yPos -W 890 -H 122 -Radius 22 -FillColor $cCardBgHi -BorderColor $cCardBorder -BorderWidth 2.0
        Draw-RoundedBox -G $G -X 870 -Y ($yPos + 22) -W 90 -H 78 -Radius 16 -FillColor $cGold -BorderColor $cGold -BorderWidth 0
        $G.DrawString($st.Num, $fontSub, $bDark, (New-RectF 870 ($yPos + 22) 90 78), $sfCenterLTR)
        $G.DrawString($st.Title, $fontCardH, $bWhite, (New-RectF 120 ($yPos + 14) 730 50), $sfRightRTL)
        $G.DrawString($st.Sub, $fontCardB, $bGold, (New-RectF 120 ($yPos + 64) 730 44), $sfRightRTL)
        $yPos += 138
    }

    $bGold.Dispose(); $bWhite.Dispose(); $bMuted.Dispose(); $bDark.Dispose()
}

# 1. Render 9:16 Safe-Square Cover PNG
$bmpCover = New-Object System.Drawing.Bitmap(1080, 1920, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
$gCover = [System.Drawing.Graphics]::FromImage($bmpCover)
$gCover.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$gCover.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
Draw-CoverFrame -G $gCover -W 1080 -H 1920
$bmpCover.Save($coverPath, [System.Drawing.Imaging.ImageFormat]::Png)
$gCover.Dispose()
$bmpCover.Dispose()
Write-Output "Rendered 9:16 Safe-Square Cover: $coverPath"

# 2. Render 4:5 Marketing Poster PNG (1080x1350)
$bmpPoster = New-Object System.Drawing.Bitmap(1080, 1350, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
$gPoster = [System.Drawing.Graphics]::FromImage($bmpPoster)
$gPoster.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$gPoster.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
Draw-StudioBackground -G $gPoster -W 1080 -H 1350 -TimeSec 1.2
Draw-RoundedBox -G $gPoster -X 50 -Y 50 -W 980 -H 1250 -Radius 36 -FillColor ([System.Drawing.Color]::FromArgb(220, 14, 21, 38)) -BorderColor $cGold -BorderWidth 3.0
$bGold = New-Object System.Drawing.SolidBrush($cGold)
$bWhite = New-Object System.Drawing.SolidBrush($cWhite)
$bMuted = New-Object System.Drawing.SolidBrush($cMuted)
$bDark  = New-Object System.Drawing.SolidBrush($cBgTop)
Draw-RoundedBox -G $gPoster -X 200 -Y 90 -W 680 -H 58 -Radius 29 -FillColor ([System.Drawing.Color]::FromArgb(45, 255, 214, 10)) -BorderColor $cGold -BorderWidth 2.0
$gPoster.DrawString("CINEFLOW AI STUDIO • الدليل التطبيقي الشامل", $fontBadge, $bGold, (New-RectF 200 90 680 58), $sfCenterRTL)
$gPoster.DrawString("أقوى مهارة لصناعة وتوليد وتحرير الفيديو", $fontTitle, $bWhite, (New-RectF 80 168 920 75), $sfCenterRTL)
Draw-RoundedBox -G $gPoster -X 110 -Y 255 -W 860 -H 88 -Radius 22 -FillColor $cGold -BorderColor $cWhite -BorderWidth 2.0
$gPoster.DrawString("بــالــذكــاء الاصــطــنــاعــي (4 خــطــوات)", $fontTitle, $bDark, (New-RectF 110 255 860 88), $sfCenterRTL)

$pSteps = @(
    @{ Num = "1"; Title = "المدخلات المرنة (بدون استبيانات معقدة)"; Desc = "اكتب فكرتك، أو أرسل فيديو متحدث للكاميرا، أو مجلد مقاطع، أو رابط فيديو مرجعي" },
    @{ Num = "2"; Title = "البحث المعمق + السكربت + البرومبت الخماسي"; Desc = "قفل اللهجة الخليجية والعربية، وهيكلة برومبت Veo 3.1 و Seedance 2.0 و Omni Flash" },
    @{ Num = "3"; Title = "المونتاج البرمجي (Remotion & HyperFrames)"; Desc = "قص الصمت مع حماية التنفس، التخطيط الرباعي، 17 ستايل، كشيدة عربية، ومعايرة -14 LUFS" },
    @{ Num = "4"; Title = "الحوكمة الآلية + الغلاف الآمن + حقيبة النشر"; Desc = "فاحص خطر الشرائح الثابتة، غلاف 1080x1080، بوستر 4:5، كاروسيل 7 شرائح، وأوصاف النشر" }
)
$py = 380
foreach ($ps in $pSteps) {
    Draw-RoundedBox -G $gPoster -X 90 -Y $py -W 900 -H 185 -Radius 24 -FillColor $cCardBgHi -BorderColor $cCardBorder -BorderWidth 2.0
    Draw-RoundedBox -G $gPoster -X 870 -Y ($py + 35) -W 90 -H 115 -Radius 18 -FillColor $cGold -BorderColor $cGold -BorderWidth 0
    $gPoster.DrawString($ps.Num, $fontHero, $bDark, (New-RectF 870 ($py + 35) 90 115), $sfCenterLTR)
    $gPoster.DrawString($ps.Title, $fontCardH, $bGold, (New-RectF 115 ($py + 22) 735 52), $sfRightRTL)
    $gPoster.DrawString($ps.Desc, $fontCardB, $bWhite, (New-RectF 115 ($py + 82) 735 80), $sfRightRTL)
    $py += 206
}
$gPoster.DrawString("github.com/husainalmualif/cineflow-ai-studio", $fontHud, $bMuted, (New-RectF 100 1225 880 45), $sfCenterLTR)
$bGold.Dispose(); $bWhite.Dispose(); $bMuted.Dispose(); $bDark.Dispose()
$bmpPoster.Save($posterPath, [System.Drawing.Imaging.ImageFormat]::Png)
$gPoster.Dispose()
$bmpPoster.Dispose()
Write-Output "Rendered 4:5 Marketing Poster: $posterPath"

# 3. Synthesize 15.0s Ambient Studio Music + Transition Chimes & Master to -14.0 LUFS
$audioFilter = "aevalsrc='0.14*sin(2*PI*130.81*t)+0.11*sin(2*PI*196.00*t)+0.09*sin(2*PI*246.94*t)+0.07*sin(2*PI*293.66*t)+0.06*sin(2*PI*392.00*t)*(0.6+0.4*sin(2*PI*0.5*t))+0.18*sin(2*PI*523.25*t)*exp(-4.0*mod(t,3.75))+0.12*sin(2*PI*659.25*t)*exp(-6.0*mod(t,3.75))':s=48000:d=15.0,lowpass=f=3200,afade=t=in:st=0:d=0.4,afade=t=out:st=14.2:d=0.8"
& ffmpeg -y -hide_banner -loglevel error -f lavfi -i $audioFilter -ac 2 -ar 48000 $rawAudio
& ffmpeg -y -hide_banner -loglevel error -i $rawAudio -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ac 2 -ar 48000 $normAudio
Write-Output "Synthesized and mastered -14.0 LUFS audio track."

# 4. Render 450 Frames (15.0s @ 30fps) via pure binary FileStream (zero UTF-8 BOM) then encode with FFmpeg
$rawBgraPath = Join-Path $OutputDir "_temp_frames.bgra"
$fileStream = [System.IO.File]::Create($rawBgraPath)

$bmp = New-Object System.Drawing.Bitmap(1080, 1920, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit

$bGold  = New-Object System.Drawing.SolidBrush($cGold)
$bWhite = New-Object System.Drawing.SolidBrush($cWhite)
$bMuted = New-Object System.Drawing.SolidBrush($cMuted)
$bDark  = New-Object System.Drawing.SolidBrush($cBgTop)
$bCyan  = New-Object System.Drawing.SolidBrush($cCyan)
$bGreen = New-Object System.Drawing.SolidBrush($cGreen)

$buffer = New-Object byte[](1080 * 1920 * 4)
$rectFull = New-Object System.Drawing.Rectangle(0, 0, 1080, 1920)

for ($f = 0; $f -lt 450; $f++) {
    $t = $f / 30.0

    if ($f -lt 3) {
        Draw-CoverFrame -G $g -W 1080 -H 1920
    } else {
        Draw-StudioBackground -G $g -W 1080 -H 1920 -TimeSec $t

        Draw-RoundedBox -G $g -X 60 -Y 160 -W 960 -H 74 -Radius 20 -FillColor $cCardBg -BorderColor $cCardBorder -BorderWidth 1.5
        $timecode = [string]::Format("REC • CINEFLOW AI • 00:00:{0:00}.{1:00}", [int][Math]::Floor($t), [int](($t % 1.0) * 30))
        $g.DrawString($timecode, $fontHud, $bGold, (New-RectF 75 160 440 74), $sfCenterLTR)

        $progW = [float](940.0 * ($t / 15.0))
        Draw-RoundedBox -G $g -X 70 -Y 222 -W $progW -H 6 -Radius 3 -FillColor $cGold -BorderColor $cGold -BorderWidth 0

        if ($t -lt 3.75) {
            $localT = $t - 0.1
            $slideIn = [Math]::Min(1.0, $localT / 0.45)
            $ease = 1.0 - [Math]::Pow(1.0 - $slideIn, 3)
            $yOffset = [float]((1.0 - $ease) * 80.0)

            $g.DrawString("المشهد 1/4 • الهوك الخاطف (R_FULL)", $fontBadge, $bCyan, (New-RectF 520 160 480 74), $sfCenterRTL)

            Draw-RoundedBox -G $g -X 65 -Y (285 + $yOffset) -W 950 -H 995 -Radius 36 -FillColor $cCardBg -BorderColor $cCardBorder -BorderWidth 2.5

            Draw-RoundedBox -G $g -X 230 -Y (330 + $yOffset) -W 620 -H 60 -Radius 30 -FillColor ([System.Drawing.Color]::FromArgb(40, 255, 214, 10)) -BorderColor $cGold -BorderWidth 2.0
            $g.DrawString("دليل الاستخدام التطبيقي • CINEFLOW AI", $fontBadge, $bGold, (New-RectF 230 (330 + $yOffset) 620 60), $sfCenterRTL)

            $g.DrawString("تـبـي تـصـنـع فـيـديـو احـتـرافـي؟", $fontHero, $bWhite, (New-RectF 90 (420 + $yOffset) 900 90), $sfCenterRTL)
            Draw-RoundedBox -G $g -X 110 -Y (530 + $yOffset) -W 860 -H 105 -Radius 24 -FillColor $cGold -BorderColor $cWhite -BorderWidth 2.0
            $g.DrawString("ســيــنــمــا فــلــو الــذكــي", $fontHero, $bDark, (New-RectF 110 (530 + $yOffset) 860 105), $sfCenterRTL)
            $g.DrawString("يجمع التوليد السينمائي والمونتاج البرمجي والنشر!", $fontSub, $bCyan, (New-RectF 90 (660 + $yOffset) 900 70), $sfCenterRTL)

            $pillars = @(
                @{ Title = "كتابة السكربت وقفل اللهجة الخليجية والعربية"; Icon = "SCRIPT & DIALECT LOCK" },
                @{ Title = "توليد سينمائي (Veo 3.1 • Seedance 2.0 • Omni)"; Icon = "CHAI 5-ASPECT CINEMA" },
                @{ Title = "مونتاج برمجي (Remotion • HyperFrames • FFmpeg)"; Icon = "60FPS MOTION STAGE" },
                @{ Title = "حوكمة الجودة + غلاف آمن 1080x1080 + حقيبة النشر"; Icon = "GOVERNANCE & PUBLISH" }
            )
            $py = 765 + $yOffset
            for ($i = 0; $i -lt 4; $i++) {
                $pDelay = $i * 0.35
                if ($localT -gt $pDelay) {
                    $pProg = [Math]::Min(1.0, ($localT - $pDelay) / 0.35)
                    $pX = [float](105.0 + (1.0 - $pProg) * 120.0)
                    Draw-RoundedBox -G $g -X $pX -Y $py -W 870 -H 102 -Radius 20 -FillColor $cCardBgHi -BorderColor $cCyanBorder -BorderWidth 1.8
                    $g.DrawString($pillars[$i].Title, $fontCardH, $bWhite, (New-RectF ($pX + 20) ($py + 10) 825 46), $sfRightRTL)
                    $g.DrawString($pillars[$i].Icon, $fontHud, $bGold, (New-RectF ($pX + 30) ($py + 58) 420 34), $sfCenterLTR)
                }
                $py += 116
            }

            $captionText = "كيف تستخدم استوديو سينما فلو الذكي خطوة بخطوة؟"
            $activeWord  = "استوديو سينما فلو الذكي"
        }
        elseif ($t -lt 7.5) {
            $localT = $t - 3.75
            $g.DrawString("المشهد 2/4 • الخطوة 1: الإدخال والتوجيه (R_LOWER)", $fontBadge, $bCyan, (New-RectF 520 160 480 74), $sfCenterRTL)

            Draw-RoundedBox -G $g -X 65 -Y 260 -W 950 -H 125 -Radius 28 -FillColor $cCardBgHi -BorderColor $cGold -BorderWidth 2.5
            $g.DrawString("الخطوة الأولى: كيف تبدأ مع المهارة؟", $fontTitle, $bGold, (New-RectF 85 270 910 60), $sfCenterRTL)
            $g.DrawString("اختر أي مدخل متوفر لديك — والمهارة تتخذ القرارات الإخراجية تلقائياً", $fontCardB, $bWhite, (New-RectF 85 332 910 42), $sfCenterRTL)

            $inputs = @(
                @{ Step = "الطريقة 1"; Title = "اكتب فكرة خام أو موضوع أو سكربت"; Desc = "مثال: «اصنع لي إعلان عطر فاخر باللهجة الخليجية /dollyin /4k»"; Tag = "Route 1 & 3: Generative Cinema / 60fps Motion" },
                @{ Step = "الطريقة 2"; Title = "أرسل فيديو متحدث للكاميرا أو مجلد مقاطع"; Desc = "مثال: «سوّي لي مونتاج للمقطع وقص الفراغات مع كابشن وموشن»"; Tag = "Route 2, 4, 5: Talking-Head / B-Roll / Podcast" },
                @{ Step = "الطريقة 3"; Title = "أرسل رابط فيديو مرجعي تحبه أو رابط موقع"; Desc = "مثال: «اصنع لي فيديو بنفس إيقاع هذا المقطع مع 3 بدائل مبتكرة»"; Tag = "Route 6, 7, 8, 9, 10: Cloner / 3D / Ink Theater" }
            )

            $iy = 410
            for ($i = 0; $i -lt 3; $i++) {
                $appear = [Math]::Min(1.0, [Math]::Max(0.0, ($localT - ($i * 0.4)) / 0.4))
                if ($appear -gt 0) {
                    $ix = [float](75.0 + (1.0 - $appear) * 140.0)
                    $isHi = (($localT - ($i * 1.1)) -ge 0 -and ($localT - ($i * 1.1)) -lt 1.2)
                    $borderC = if ($isHi) { $cGold } else { $cCyanBorder }
                    $bw = if ($isHi) { 3.2 } else { 1.8 }
                    Draw-RoundedBox -G $g -X $ix -Y $iy -W 930 -H 192 -Radius 26 -FillColor $cCardBg -BorderColor $borderC -BorderWidth $bw
                    Draw-RoundedBox -G $g -X ($ix + 740) -Y ($iy + 20) -W 165 -H 48 -Radius 16 -FillColor $cGold -BorderColor $cGold -BorderWidth 0
                    $g.DrawString($inputs[$i].Step, $fontBadge, $bDark, (New-RectF ($ix + 740) ($iy + 20) 165 48), $sfCenterRTL)
                    $g.DrawString($inputs[$i].Title, $fontCardH, $bWhite, (New-RectF ($ix + 25) ($iy + 16) 695 52), $sfRightRTL)
                    $g.DrawString($inputs[$i].Desc, $fontCardB, $bMuted, (New-RectF ($ix + 25) ($iy + 76) 880 48), $sfRightRTL)
                    $g.DrawString($inputs[$i].Tag, $fontHud, $bCyan, (New-RectF ($ix + 25) ($iy + 134) 880 40), $sfCenterLTR)
                }
                $iy += 215
            }

            Draw-RoundedBox -G $g -X 75 -Y 1075 -W 930 -H 205 -Radius 24 -FillColor $cCardBgHi -BorderColor $cGold -BorderWidth 2.0
            $g.DrawString("التوجيه الآلي الذكي إلى 12 مسار إنتاج ومونتاج", $fontCardH, $bGold, (New-RectF 95 1090 890 50), $sfCenterRTL)
            $g.DrawString("توليد سينمائي • مونتاج متحدث • موشن 60fps • مونتاج إيقاعي • بودكاست", $fontCardB, $bWhite, (New-RectF 95 1150 890 48), $sfCenterRTL)
            $g.DrawString("شروحات 3D • وثائقي CLIP • مسرح الحبر • عوالم 3D • مستنسخ مرجعي", $fontCardB, $bCyan, (New-RectF 95 1208 890 48), $sfCenterRTL)

            $captionText = "الخطوة الأولى: اكتب فكرتك أو أرسل مقطعك للتوجيه الآلي"
            $activeWord  = "12 مسار إنتاج"
        }
        elseif ($t -lt 11.25) {
            $localT = $t - 7.5
            $g.DrawString("المشهد 3/4 • التوليد والمونتاج (R_DOWN Split)", $fontBadge, $bCyan, (New-RectF 520 160 480 74), $sfCenterRTL)

            Draw-RoundedBox -G $g -X 65 -Y 260 -W 950 -H 510 -Radius 28 -FillColor $cCardBg -BorderColor $cGold -BorderWidth 2.5
            $g.DrawString("الخطوة 2: البرومبت الخماسي وحوكمة رصيد التوليد", $fontCardH, $bGold, (New-RectF 85 275 910 55), $sfCenterRTL)

            $chaiAspects = @(
                "[1. Subject: ثبات الهوية 3-6 سمات]",
                "[2. Subject Motion: حركة الكائن]",
                "[3. Scene: البيئة وفصل الطبقات]",
                "[4. Spatial Framing: حجم اللقطة]",
                "[5. Camera: فصل الإزاحة والدوران والعدسة]"
            )
            $cy = 345
            for ($k = 0; $k -lt 5; $k++) {
                $active = ([int]($localT * 2.0) % 5) -eq $k
                $bgC = if ($active) { [System.Drawing.Color]::FromArgb(75, 255, 214, 10) } else { $cCardBgHi }
                Draw-RoundedBox -G $g -X 95 -Y $cy -W 890 -H 62 -Radius 14 -FillColor $bgC -BorderColor $cCardBorder -BorderWidth 1.2
                $g.DrawString($chaiAspects[$k], $fontCardB, $bWhite, (New-RectF 115 $cy 850 62), $sfCenterRTL)
                $cy += 72
            }
            $g.DrawString("Nano Banana (0-Credit) -> Omni Flash 360p/720p -> Veo 3.1 / Seedance 2.0", $fontHud, $bGreen, (New-RectF 85 710 910 45), $sfCenterLTR)

            Draw-RoundedBox -G $g -X 65 -Y 795 -W 950 -H 490 -Radius 28 -FillColor $cCardBgHi -BorderColor $cCyan -BorderWidth 2.5
            $g.DrawString("الخطوة 3: المونتاج البرمجي ومحرّكا التركيب", $fontCardH, $bCyan, (New-RectF 85 810 910 55), $sfCenterRTL)
            $g.DrawString("• قص الصمت (-32dB) مع حماية التنفس (120ms/150ms) وتدقيق Whisper", $fontCardB, $bWhite, (New-RectF 105 875 870 46), $sfRightRTL)
            $g.DrawString("• التخطيط الرباعي (R_FULL / R_DOWN / R_LOWER + Headout / R_OFF)", $fontCardB, $bWhite, (New-RectF 105 925 870 46), $sfRightRTL)
            $g.DrawString("• 17 ستايل تصميمي + كشيدة عربية آمنة خلف الرأس + معايرة -14 LUFS", $fontCardB, $bGold, (New-RectF 105 975 870 46), $sfRightRTL)

            Draw-RoundedBox -G $g -X 95 -Y 1045 -W 890 -H 200 -Radius 20 -FillColor $cBgTop -BorderColor $cCyanBorder -BorderWidth 1.5
            for ($b = 0; $b -lt 36; $b++) {
                $bx = 120 + ($b * 24)
                $bh = [float](25.0 + [Math]::Abs([Math]::Sin(($t * 6.0) + ($b * 0.45))) * 110.0)
                $by = 1145.0 - ($bh / 2.0)
                $barBrush = if (($b / 36.0) -lt ($localT / 3.75)) { $bGold } else { $bCyan }
                $g.FillRectangle($barBrush, $bx, $by, 14, $bh)
            }
            $playheadX = [float](120.0 + ($localT / 3.75) * 840.0)
            $penPlay = New-Object System.Drawing.Pen($cWhite, 3.0)
            $g.DrawLine($penPlay, $playheadX, 1055, $playheadX, 1235)
            $penPlay.Dispose()

            $captionText = "الخطوة 2 و3: توليد البرومبت الخماسي والمونتاج البرمجي"
            $activeWord  = "Remotion & HyperFrames"
        }
        else {
            $localT = $t - 11.25
            $g.DrawString("المشهد 4/4 • الحوكمة والتسليم الشامل (Outro)", $fontBadge, $bGreen, (New-RectF 520 160 480 74), $sfCenterRTL)

            Draw-RoundedBox -G $g -X 140 -Y 255 -W 800 -H 140 -Radius 28 -FillColor $cGold -BorderColor $cWhite -BorderWidth 2.5
            $g.DrawString("CINEFLOW AI STUDIO", $fontTitle, $bDark, (New-RectF 140 265 800 65), $sfCenterLTR)
            $g.DrawString("استوديو سينما فلو الذكي • جاهز للعمل الفوري", $fontSub, $bDark, (New-RectF 140 330 800 55), $sfCenterRTL)

            $checks = @(
                "✓ فحص خطر الشرائح الثابتة (Slideshow Risk: STRONG)",
                "✓ التزام الحركة الفعلية (70%+ Motion-Led Promise)",
                "✓ المراجعة الذاتية الثلاثية (CHAI 3-Axis QA Passed)",
                "✓ غلاف أول فريم آمن (1080x1080) + بوستر إعلاني 4:5",
                "✓ كاروسيل إنستجرام (7 شرائح) + حقيبة النشر الكاملة"
            )
            $cky = 425
            for ($c = 0; $c -lt 5; $c++) {
                $showCheck = ($localT - ($c * 0.25)) -gt 0
                if ($showCheck) {
                    Draw-RoundedBox -G $g -X 75 -Y $cky -W 930 -H 104 -Radius 20 -FillColor $cCardBgHi -BorderColor $cGreen -BorderWidth 2.0
                    $g.DrawString($checks[$c], $fontCardH, $bWhite, (New-RectF 100 $cky 880 104), $sfRightRTL)
                }
                $cky += 118
            }

            Draw-RoundedBox -G $g -X 75 -Y 1040 -W 930 -H 235 -Radius 28 -FillColor $cCardBg -BorderColor $cGold -BorderWidth 3.0
            $g.DrawString("ابدأ الآن: اكتب فكرتك أو أرسل مقطعك في المحادثة!", $fontSub, $bGold, (New-RectF 95 1060 890 60), $sfCenterRTL)
            $g.DrawString("أو شغّل المترجم: Compile-CineFlowBlueprint.ps1 / cineflow_compiler.py", $fontCardB, $bWhite, (New-RectF 95 1130 890 50), $sfCenterRTL)
            $g.DrawString("github.com/husainalmualif/cineflow-ai-studio", $fontHud, $bCyan, (New-RectF 95 1195 890 50), $sfCenterLTR)

            $captionText = "استلم الفيديو والغلاف وحقيبة النشر فوراً.. جرب المهارة الآن!"
            $activeWord  = "جرب المهارة الآن!"
        }

        Draw-RoundedBox -G $g -X 65 -Y 1315 -W 950 -H 145 -Radius 24 -FillColor ([System.Drawing.Color]::FromArgb(235, 10, 15, 28)) -BorderColor $cGold -BorderWidth 2.0
        $g.DrawString($captionText, $fontCaption, $bWhite, (New-RectF 85 1325 910 68), $sfCenterRTL)
        $g.DrawString("★ " + $activeWord + " ★", $fontCardB, $bGold, (New-RectF 85 1396 910 52), $sfCenterRTL)
    }

    $bmpData = $bmp.LockBits($rectFull, [System.Drawing.Imaging.ImageLockMode]::ReadOnly, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    [System.Runtime.InteropServices.Marshal]::Copy($bmpData.Scan0, $buffer, 0, $buffer.Length)
    $bmp.UnlockBits($bmpData)
    $fileStream.Write($buffer, 0, $buffer.Length)
}

$fileStream.Flush()
$fileStream.Close()

& ffmpeg -y -hide_banner -loglevel error -f rawvideo -vcodec rawvideo -pix_fmt bgra -s 1080x1920 -r 30 -i $rawBgraPath -i $normAudio -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -g 30 -keyint_min 30 -c:a aac -b:a 192k -shortest -movflags +faststart $videoPath

$bGold.Dispose(); $bWhite.Dispose(); $bMuted.Dispose(); $bDark.Dispose(); $bCyan.Dispose(); $bGreen.Dispose()
$g.Dispose()
$bmp.Dispose()

Remove-Item -Path $rawBgraPath -Force -ErrorAction SilentlyContinue
Remove-Item -Path $rawAudio -Force -ErrorAction SilentlyContinue
Remove-Item -Path $normAudio -Force -ErrorAction SilentlyContinue

$srtContent = @"
1
00:00:00,100 --> 00:00:03,750
كيف تستخدم استوديو سينما فلو الذكي خطوة بخطوة؟

2
00:00:03,750 --> 00:00:07,500
الخطوة الأولى: اكتب فكرتك أو أرسل مقطعك للتوجيه الآلي

3
00:00:07,500 --> 00:00:11,250
الخطوة 2 و3: توليد البرومبت الخماسي والمونتاج البرمجي

4
00:00:11,250 --> 00:00:15,000
استلم الفيديو والغلاف وحقيبة النشر فوراً.. جرب المهارة الآن!
"@
[System.IO.File]::WriteAllText($srtPath, $srtContent, (New-Object System.Text.UTF8Encoding($false)))

Write-Output "Rendered Master Tutorial Video: $videoPath"
Write-Output "Rendered Arabic SRT Subtitles: $srtPath"
