#!/usr/bin/env python3
"""
Title Tag & Meta Description Optimizer for Evident Scientific
Crawls pages, extracts content, and generates SEO-optimized title tags and meta descriptions.
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
import time
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse

URLS = """https://evidentscientific.com/en/microscope-resource
https://evidentscientific.com/en/authors/manoel-veiga
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/oculars
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/introduction
https://evidentscientific.com/en/legal/privacy
https://evidentscientific.com/en/microscope-resource/video-gallery
https://evidentscientific.com/en/microscope-resource/image-gallery
https://evidentscientific.com/en/microscope-resource/knowledge-hub/photomicrography
https://evidentscientific.com/en/authors/ryoji-kitamura
https://evidentscientific.com/en/authors/tasha-joy
https://evidentscientific.com/en/support
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/lycopodiumrootexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/maplepollenexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/beetfleshyrootexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/carnationleafexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/coleusstemexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/cottonwoodpollenexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/selaginellastrobilusexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/potatotuberexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/redseaweedexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/cornrustexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/selaginellastemexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/elderberrylenticelexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/cornproprootexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/orchidrootexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/redalgaeexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/ligustrumleafexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/buttercupstemexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/lilacleafexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/castorbeanseedexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/porphyraexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/dandelionfruitexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/grassleafexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/sunflowerleafexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/lycopodiumleafexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/tsugaleafexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/cycadleafexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/rubbertreeleafexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/carrottaprootexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/cupfungusexlarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/fluorhome
https://evidentscientific.com/en/light/modular-microscopes
https://evidentscientific.com/en/support/customer-service
https://evidentscientific.com/en/landing/truai
https://evidentscientific.com/en/webinars
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/aberrations
https://evidentscientific.com/en/oem-components/tube-lens-units
https://evidentscientific.com/en/microscope-resource/tutorials/eyeball
https://evidentscientific.com/en/microscope-resource/tutorials/microassembly
https://evidentscientific.com/en/microscope-resource/knowledge-hub/webresources
https://evidentscientific.com/en/authors/enrico-poege
https://evidentscientific.com/en/locations
https://evidentscientific.com/en/legal/cookie-policy
https://evidentscientific.com/en/legal/privacy-japan
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/miscellaneous
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/fibers
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/ginkgostemexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/lilyflowerbudexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/pearfruitsclereidsexlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/cactusstemexlarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/darkfieldindex
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/polarized/polarizedhome
https://evidentscientific.com/en/microscope-resource/image-gallery/plants/pages/ginkgoembryoexlarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasecontrast/phaseindex
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/rheinberg
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/augitlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/dogfishsharkskinscaleslarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/lunglarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/braincellslarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/boltingclothlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/waterflealarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/skinhairfolliclelarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/waterlilyleaflarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/leafscalelarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/skingland1large
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/fibroblastlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/foraminiferalarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/graycastironlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/granophyrelarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/lungmovatstainlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/vitaminb6large
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/ddtlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/insectantennaelarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/fernstalkxsectionlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/plantstemlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/spongespiculelarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/jellyfishedgeofmantlelarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/woodradialsection1large
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/striatedmusclelongsection1large
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/augiteinbasaltlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/hippuricacidlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/stomatesguardcellsofleaflarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/injectedcapillariesskinlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/thyroid1large
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/castironlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/vitaminc1large
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/blowflymouthpartslarge
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/mediumcarbonsteel1large
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/ferrosilicon1large
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/gobletcellsgut1large
https://evidentscientific.com/en/microscope-resource/image-gallery/abramowitz/pages/seaurchinspine1large
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/confocal/fluorochromedata
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/confocal/detectorsintro
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/lasersintro
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/tirf/olympusaptirf
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/cells/cos7/cos7sb3
https://evidentscientific.com/en/microscope-resource/knowledge-hub/photomicrography/filmexposure
https://evidentscientific.com/en/microscope-resource/knowledge-hub/photomicrography/filmbasics
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/immersion
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/illumination
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/componenthome
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/aberrationhome
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/transkohler
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/imageformationhome
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/sources
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/kohler
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/ergonomics/ergonomicshome
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/stage
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/tubelength
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/condensers
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/reflectkohler
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/magnification
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/lenseshome
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/mtfhome
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/imagebrightness
https://evidentscientific.com/en/microscope-resource/knowledge-hub/digital-imaging/olympusdp10
https://evidentscientific.com/en/microscope-resource/knowledge-hub/digital-imaging/videobasics
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/dic/dicgallery/polypropylenefiberslarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/dic/dicgallery/daphnialarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/dic/dicgallery/downfeatherslarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/dic/dicgallery/grammaruslarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/dic/dicgallery/wildsilklarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/dic/dicgallery/spirogyralarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/dic/dicgallery/lilylarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/dic/dicgallery/ancylostomalarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/dic/dicgallery/triacetatefiberslarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/dic/dicgallery/chickenembryolenslarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/dic/dicgallery/diatomfrustulelarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/speedoflight
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/interference
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/polarization
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/primaryhome
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/colortemp
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/refractionhome
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/mirrorhome
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/laserhome
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/lightsourceshome
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/particleorwave
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/electromaghome
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/filter
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/reflectionhome
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/diffraction
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/birefringence
https://evidentscientific.com/en/authors/akira-saito
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/prismsbeamsplittershome
https://evidentscientific.com/en/support/sds
https://evidentscientific.com/en/news
https://evidentscientific.com/en/support/product-warranty
https://evidentscientific.com/en/downloads/manuals
https://evidentscientific.com/en/authors/robert-bellinger
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/fluorosources
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/anatomy/anatomyhome
https://evidentscientific.com/en/authors/dr-sergej-bock
https://evidentscientific.com/en/authors/annegret-janovsky
https://evidentscientific.com/en/landing/truai-technology
https://evidentscientific.com/en/microscope-resource/tutorials/argonkryptonlaser
https://evidentscientific.com/en/microscope-resource/tutorials/imageformation/airydiskbasics
https://evidentscientific.com/en/microscope-resource/tutorials/lasers/argonionlaser
https://evidentscientific.com/en/microscope-resource/tutorials/hecdlasers
https://evidentscientific.com/en/microscope-resource/tutorials/lasers/diodelasers
https://evidentscientific.com/en/microscope-resource/tutorials/henelasers
https://evidentscientific.com/en/microscope-resource/tutorials/pockelscell
https://evidentscientific.com/en/microscope-resource/tutorials/lasers/stimulatedemission
https://evidentscientific.com/en/microscope-resource/tutorials/aperturescanner
https://evidentscientific.com/en/microscope-resource/tutorials/filters/aotf
https://evidentscientific.com/en/legal/terms-of-use
https://evidentscientific.com/en/microscope-resource/tutorials/aberrations/slipcorrection
https://evidentscientific.com/en/microscope-resource/tutorials/aberrations/curvatureoffield
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/fieldcurvature
https://evidentscientific.com/en/authors/rebecca-chandler
https://evidentscientific.com/en/authors/francesco-piscani
https://evidentscientific.com/en/authors/philip-graham
https://evidentscientific.com/en/authors/dr-peter-bscher
https://evidentscientific.com/en/landing/trusight
https://evidentscientific.com/en/microscope-resource/tutorials/microscopy/airydiscs2
https://evidentscientific.com/en/downloads/oem
https://evidentscientific.com/en/microscope-resource/knowledge-hub/resources/listings
https://evidentscientific.com/en/microscope-resource/knowledge-hub/resources/general
https://evidentscientific.com/en/microscope-resource/knowledge-hub/resources/deconvolutionweb
https://evidentscientific.com/en/microscope-resource/knowledge-hub/resources/antibodies
https://evidentscientific.com/en/microscope-resource/knowledge-hub/resources/lasers
https://evidentscientific.com/en/microscope-resource/knowledge-hub/resources/probes
https://evidentscientific.com/en/microscope-resource/knowledge-hub/resources/virtuallinks
https://evidentscientific.com/en/microscope-resource/knowledge-hub/resources/livecells
https://evidentscientific.com/en/microscope-resource/knowledge-hub/resources/history
https://evidentscientific.com/en/microscope-resource/knowledge-hub/resources/digital
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/pages/ctenoidfishscalelarge
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/pages/shortfiberasbestoslarge
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/pages/orlonlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/pages/tencellarge
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/pages/polybenzimidazolelarge
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/pages/cottonlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/pages/nylonlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/pages/acetatefiberlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/pages/ramielarge
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/pages/cuprammoniumrayonlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/pages/saranlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/pages/spectra1000large
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/pages/flaxlarge
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/pages/rawsilkthrownlarge
https://evidentscientific.com/en/microscope-resource/video-gallery/pond-scum/protozoa/amoeba
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/pages/hemplarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/rawmeat
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/humanflea
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/humanspinalcord
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/humanroundworm
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/leech
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/pinewood
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/dogtick
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/fleas
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/mousekidney
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/guineapighair
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/mouseintestine
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/ant
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/brownrotofpeach
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/favabean
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/basswoodstem
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/lonestartick
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/corn
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/antelopehair
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/milkweedfibers
https://evidentscientific.com/en/microscope-resource/tutorials/nearfield/vanderwaal
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/gallery/cornsmut
https://evidentscientific.com/en/microscope-resource/tutorials/components/perfectlens
https://evidentscientific.com/en/microscope-resource/tutorials/lenses/simplemagnification
https://evidentscientific.com/en/microscope-resource/tutorials/aberrations/astigmatism
https://evidentscientific.com/en/microscope-resource/tutorials/components/condenser
https://evidentscientific.com/en/microscope-resource/tutorials/microscopy/focallength
https://evidentscientific.com/en/microscope-resource/tutorials/infinityoptics/offaxisrays
https://evidentscientific.com/en/microscope-resource/tutorials/imageformation/airydiskformation
https://evidentscientific.com/en/microscope-resource/tutorials/kohler/filamentalign
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/image
https://evidentscientific.com/en/microscope-resource/tutorials/kohler/condensercones
https://evidentscientific.com/en/microscope-resource/tutorials/kohler/conjugate
https://evidentscientific.com/en/microscope-resource/tutorials/kohler/diopter
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/fluorescence/reflectlightpaths
https://evidentscientific.com/en/microscope-resource/tutorials/lenses/simplethinlens
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/infinityintro
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/mtfintro
https://evidentscientific.com/en/microscope-resource/tutorials/digital-imaging/processing/backgroundsubtraction
https://evidentscientific.com/en/microscope-resource/tutorials/digital-imaging/processing/gamma
https://evidentscientific.com/en/microscope-resource/tutorials/digital-imaging/processing/unsharpmask
https://evidentscientific.com/en/microscope-resource/tutorials/digital-imaging/processing/spatialresolution
https://evidentscientific.com/en/microscope-resource/tutorials/digital-imaging/processing/bitdepth
https://evidentscientific.com/en/microscope-resource/tutorials/video/videoscan
https://evidentscientific.com/en/microscope-resource/tutorials/digital-imaging/avalanche
https://evidentscientific.com/en/microscope-resource/tutorials/digital-imaging/ccd/frametransfer
https://evidentscientific.com/en/microscope-resource/tutorials/photomultiplier
https://evidentscientific.com/en/microscope-resource/tutorials/digital-imaging/ebccd
https://evidentscientific.com/en/microscope-resource/knowledge-hub/digital-imaging/concepts/avalanche
https://evidentscientific.com/en/microscope-resource/knowledge-hub/digital-imaging/concepts/twophase
https://evidentscientific.com/en/microscope-resource/knowledge-hub/digital-imaging/concepts/dynamicrange
https://evidentscientific.com/en/microscope-resource/knowledge-hub/digital-imaging/concepts/binning
https://evidentscientific.com/en/microscope-resource/knowledge-hub/digital-imaging/concepts/fourphase
https://evidentscientific.com/en/microscope-resource/knowledge-hub/digital-imaging/concepts/electronicshutter
https://evidentscientific.com/en/microscope-resource/knowledge-hub/digital-imaging/concepts/microlensarray
https://evidentscientific.com/en/microscope-resource/knowledge-hub/digital-imaging/concepts/fullframe
https://evidentscientific.com/en/microscope-resource/knowledge-hub/digital-imaging/concepts/blooming
https://evidentscientific.com/en/microscope-resource/knowledge-hub/digital-imaging/concepts/threephase
https://evidentscientific.com/en/microscope-resource/knowledge-hub/digital-imaging/concepts/scanningformats
https://evidentscientific.com/en/microscope-resource/knowledge-hub/digital-imaging/concepts/quantumefficiency
https://evidentscientific.com/en/microscope-resource/tutorials/digital-imaging/processing/convolutionkernels
https://evidentscientific.com/en/microscope-resource/tutorials/digital-imaging/processing/fouriertransform
https://evidentscientific.com/en/microscope-resource/tutorials/digital-imaging/processing/lineintensityscan
https://evidentscientific.com/en/microscope-resource/tutorials/digital-imaging/processing/complementimage
https://evidentscientific.com/en/microscope-resource/tutorials/digital-imaging/processing/whitebalance
https://evidentscientific.com/en/microscope-resource/tutorials/humanvision/colorblindness
https://evidentscientific.com/en/microscope-resource/tutorials/humanvision/accommodation
https://evidentscientific.com/en/microscope-resource/tutorials/prismsandbeamsplitters/commonprisms
https://evidentscientific.com/en/microscope-resource/tutorials/prismsandbeamsplitters/rightangleprisms
https://evidentscientific.com/en/microscope-resource/tutorials/reflection/reflectionangles
https://evidentscientific.com/en/microscope-resource/tutorials/leds/basicoperation
https://evidentscientific.com/en/microscope-resource/tutorials/moire
https://evidentscientific.com/en/microscope-resource/tutorials/prism
https://evidentscientific.com/en/microscope-resource/tutorials/particleorwave/refraction
https://evidentscientific.com/en/microscope-resource/tutorials/fuelcell
https://evidentscientific.com/en/microscope-resource/tutorials/diffraction
https://evidentscientific.com/en/microscope-resource/tutorials/mirrors/concave
https://evidentscientific.com/en/microscope-resource/tutorials/mirrors/convex
https://evidentscientific.com/en/microscope-resource/tutorials/photosynthesis
https://evidentscientific.com/en/microscope-resource/knowledge-hub/virtual/polarizing
https://evidentscientific.com/en/microscope-resource/tutorials/photomicrography/nomograph
https://evidentscientific.com/en/microscope-resource/tutorials/photomicrography/ccd/shutter
https://evidentscientific.com/en/microscope-resource/tutorials/photomicrography/ccd/binning
https://evidentscientific.com/en/microscope-resource/tutorials/ccd
https://evidentscientific.com/en/microscope-resource/tutorials/photomicrography/fluorescenceoculars
https://evidentscientific.com/en/microscope-resource/tutorials/imageformation/siemensteststars
https://evidentscientific.com/en/microscope-resource/tutorials/photomicrography/didymium
https://evidentscientific.com/en/microscope-resource/tutorials/mtf/frequency
https://evidentscientific.com/en/microscope-resource/knowledge-hub/photomicrography/negativefaults
https://evidentscientific.com/en/microscope-resource/knowledge-hub/photomicrography/bwfaults
https://evidentscientific.com/en/microscope-resource/tutorials/aberrations/chromatic
https://evidentscientific.com/en/microscope-resource/tutorials/microscopy/filament
https://evidentscientific.com/en/microscope-resource/tutorials/microscopy/diaphragm
https://evidentscientific.com/en/microscope-resource/tutorials/stage
https://evidentscientific.com/en/microscope-resource/tutorials/lasers/simplelaser
https://evidentscientific.com/en/microscope-resource/tutorials/aberrations/spherical
https://evidentscientific.com/en/microscope-resource/tutorials/aberrations/coma
https://evidentscientific.com/en/authors/lauren-alvarenga
https://evidentscientific.com/en/learn
https://evidentscientific.com/en/insights
https://evidentscientific.com/en/microscope-resource/image-gallery/polarizedlight/pages/dinobonelarge
https://evidentscientific.com/en/microscope-resource/image-gallery/ratbrain/pages/lateralventricle
https://evidentscientific.com/en/microscope-resource/image-gallery/ratbrain/pages/hypothalamus
https://evidentscientific.com/en/microscope-resource/image-gallery/ratbrain/pages/striatum
https://evidentscientific.com/en/microscope-resource/image-gallery/ratbrain/pages/thalamus
https://evidentscientific.com/en/microscope-resource/image-gallery/ratbrain/pages/cerebellum
https://evidentscientific.com/en/microscope-resource/image-gallery/ratbrain/pages/amygdala
https://evidentscientific.com/en/microscope-resource/image-gallery/ratbrain/pages/bloodvessel
https://evidentscientific.com/en/microscope-resource/image-gallery/ratbrain/pages/pons
https://evidentscientific.com/en/microscope-resource/image-gallery/ratbrain/pages/dentategyrus
https://evidentscientific.com/en/microscope-resource/image-gallery/ratbrain/pages/medullaoblongata
https://evidentscientific.com/en/microscope-resource/image-gallery/ratbrain/pages/longitudinalfissure
https://evidentscientific.com/en/microscope-resource/image-gallery/ratbrain/pages/thirdventricle
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/brightfieldgallery/amphiumaliver40xlarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/brightfieldgallery/zamiastem40xlarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/brightfieldgallery/mammaliangraafianfollicle40xlarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/brightfieldgallery/cerebrum40xlarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/anatomy/brightfieldgallery/amphibianskin20xlarge
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/darkfieldgallery/moonrock
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/darkfieldgallery/benzimidazole
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/darkfieldgallery/mink
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/darkfieldgallery/lcdna
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/darkfieldgallery/mortdiatom
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/darkfieldgallery/sawdust
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/darkfieldgallery/lapis
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/peachbrownrot
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/fishskin
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/agatizeddinobone
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/keloidscars
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/fishgills
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/desmids
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/rotifers
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/cedarapplerust
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/bronchiogeniccarcinoma
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/pollen
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/grapemildew
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/tmv
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/snakeskin
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/tobaccobluemold
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/hydatid
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/birdskin
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/amphioxus
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/starfisharm
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/wheatrust
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/squamouscellpapilloma
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/bronchopneumonia
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/livercirrhosis
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/phasegallery/starfishtestes
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/oblique/obliqueintro
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/darkfield
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/confocal/applications/stemcells
https://evidentscientific.com/en/microscope-resource/tutorials/colocalization
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/confocal/applications/cameleons
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/confocal/applications/epitopetagging
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/polarized/polmicroalignment
https://evidentscientific.com/en/microscope-resource/tutorials/polarizedlight/brewster
https://evidentscientific.com/en/microscope-resource/knowledge-hub/virtual/virtualpolarized
https://evidentscientific.com/en/microscope-resource/tutorials/polarizedlight/filters
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/polarized/configuration
https://evidentscientific.com/en/microscope-resource/tutorials/polarizedlight/nicol
https://evidentscientific.com/en/microscope-resource/tutorials/dic/desenarmont
https://evidentscientific.com/en/microscope-resource/knowledge-hub/virtual/opticalsectioning
https://evidentscientific.com/en/microscope-resource/tutorials/phasecontrast/phasemicroscope
https://evidentscientific.com/en/microscope-resource/knowledge-hub
https://evidentscientific.com/en/microscope-resource/tutorials/interference
https://evidentscientific.com/en/microscope-resource/tutorials/contrast/phaserefract
https://evidentscientific.com/en/microscope-resource/tutorials/rheinberg
https://evidentscientific.com/en/microscope-resource/tutorials/nearfield/mechanicaloscillator
https://evidentscientific.com/en/microscope-resource/knowledge-hub/techniques/nearfield/nearfieldintro
https://evidentscientific.com/en/microscope-resource/tutorials/doubleslit
https://evidentscientific.com/en/microscope-resource/tutorials/primarycolors/colorfilters
https://evidentscientific.com/en/microscope-resource/tutorials/primarycolors/colorseparation
https://evidentscientific.com/en/microscope-resource/tutorials/primarycolors/additiveprimaries
https://evidentscientific.com/en/microscope-resource/tutorials/primarycolors/subtractiveprimaries
https://evidentscientific.com/en/microscope-resource/tutorials/colortemperature
https://evidentscientific.com/en/microscope-resource/tutorials/refraction/fishtank
https://evidentscientific.com/en/microscope-resource/tutorials/prismsandbeamsplitters/wedgeprisms
https://evidentscientific.com/en/microscope-resource/tutorials/refraction/refractionangles
https://evidentscientific.com/en/microscope-resource/tutorials/mirrors/convexmirrors
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/mirrorsintro
https://evidentscientific.com/en/microscope-resource/tutorials/mirrors/concavemirrors
https://evidentscientific.com/en/microscope-resource/tutorials/lasers/compactdisk
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/lightsourcesintro
https://evidentscientific.com/en/microscope-resource/knowledge-hub/lightandcolor/fluorointroduction
https://evidentscientific.com/en/microscope-resource/tutorials/particleorwave/diffraction
https://evidentscientific.com/en/microscope-resource/tutorials/radiowavetuner
https://evidentscientific.com/en/microscope-resource/tutorials/electromagnetic
https://evidentscientific.com/en/microscope-resource/tutorials/jablonski/lightandcolor
https://evidentscientific.com/en/authors/hamish-rossell
https://evidentscientific.com/en/authors/shodai-hosono
https://evidentscientific.com/en/authors/masato-yabe
https://evidentscientific.com/en/microscope-resource/tutorials/fieldcurvature
https://evidentscientific.com/en/authors/kei-sato
https://evidentscientific.com/en/authors/marcus-krauel""".strip().split("\n")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}


def extract_page_content(url):
    """Crawl a single page and extract key SEO content."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=30, allow_redirects=True)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        # Extract current title
        title_tag = soup.find("title")
        current_title = title_tag.get_text(strip=True) if title_tag else ""

        # Extract current meta description
        meta_desc = soup.find("meta", attrs={"name": "description"})
        current_desc = meta_desc.get("content", "").strip() if meta_desc else ""

        # Extract H1
        h1 = soup.find("h1")
        h1_text = h1.get_text(strip=True) if h1 else ""

        # Extract H2s
        h2s = [h.get_text(strip=True) for h in soup.find_all("h2")][:5]

        # Extract main content paragraphs
        paragraphs = []
        for p in soup.find_all("p"):
            text = p.get_text(strip=True)
            if len(text) > 30:
                paragraphs.append(text)
            if len(paragraphs) >= 5:
                break

        # Extract breadcrumb if available
        breadcrumb = ""
        bc_nav = soup.find("nav", {"aria-label": re.compile(r"breadcrumb", re.I)})
        if bc_nav:
            breadcrumb = " > ".join(
                [a.get_text(strip=True) for a in bc_nav.find_all("a")]
            )

        return {
            "url": url,
            "status": resp.status_code,
            "current_title": current_title,
            "current_meta_description": current_desc,
            "h1": h1_text,
            "h2s": " | ".join(h2s),
            "content_preview": " ".join(paragraphs)[:500],
            "breadcrumb": breadcrumb,
        }
    except Exception as e:
        return {
            "url": url,
            "status": f"ERROR: {str(e)}",
            "current_title": "",
            "current_meta_description": "",
            "h1": "",
            "h2s": "",
            "content_preview": "",
            "breadcrumb": "",
        }


def categorize_url(url):
    """Categorize URL by its path pattern."""
    path = urlparse(url).path
    if "/authors/" in path:
        return "author"
    elif "/image-gallery/plants/pages/" in path:
        return "image_plant"
    elif "/image-gallery/polarizedlight/pages/" in path:
        return "image_polarized"
    elif "/image-gallery/abramowitz/pages/" in path:
        return "image_abramowitz"
    elif "/image-gallery/ratbrain/pages/" in path:
        return "image_ratbrain"
    elif "/image-gallery/polarizedlight/" in path:
        return "image_polarized_index"
    elif "/image-gallery/" in path:
        return "image_gallery"
    elif "/video-gallery/" in path:
        return "video_gallery"
    elif "/tutorials/" in path:
        return "tutorial"
    elif "/knowledge-hub/techniques/fluorescence/gallery/" in path:
        return "image_fluorescence"
    elif "/knowledge-hub/techniques/dic/dicgallery/" in path:
        return "image_dic"
    elif "/knowledge-hub/techniques/darkfieldgallery/" in path:
        return "image_darkfield"
    elif "/knowledge-hub/techniques/phasegallery/" in path:
        return "image_phase"
    elif "/knowledge-hub/anatomy/brightfieldgallery/" in path:
        return "image_brightfield"
    elif "/knowledge-hub/digital-imaging/concepts/" in path:
        return "digital_concept"
    elif "/knowledge-hub/digital-imaging/" in path:
        return "digital_imaging"
    elif "/knowledge-hub/techniques/" in path:
        return "technique"
    elif "/knowledge-hub/anatomy/" in path:
        return "anatomy"
    elif "/knowledge-hub/lightandcolor/" in path:
        return "light_color"
    elif "/knowledge-hub/photomicrography/" in path:
        return "photomicrography"
    elif "/knowledge-hub/resources/" in path:
        return "resource_links"
    elif "/knowledge-hub/virtual/" in path:
        return "virtual_microscope"
    elif "/knowledge-hub" in path:
        return "knowledge_hub"
    elif "/legal/" in path:
        return "legal"
    elif "/support/" in path:
        return "support"
    elif "/landing/" in path:
        return "landing"
    elif "/webinars" in path:
        return "webinars"
    elif "/news" in path:
        return "news"
    elif "/locations" in path:
        return "locations"
    elif "/downloads/" in path:
        return "downloads"
    elif "/oem-components/" in path:
        return "oem"
    elif "/light/" in path:
        return "product"
    elif "/learn" in path:
        return "learn"
    elif "/insights" in path:
        return "insights"
    elif "/microscope-resource" in path:
        return "resource_center"
    else:
        return "other"


def crawl_all_urls():
    """Crawl all URLs with concurrent requests."""
    results = []
    total = len(URLS)
    print(f"Crawling {total} URLs...")

    with ThreadPoolExecutor(max_workers=10) as executor:
        future_to_url = {executor.submit(extract_page_content, url): url for url in URLS}
        for i, future in enumerate(as_completed(future_to_url), 1):
            result = future.result()
            results.append(result)
            status = result["status"]
            if i % 25 == 0 or i == total:
                print(f"  Progress: {i}/{total} pages crawled")

    return results


def save_crawl_data(results):
    """Save raw crawl data to JSON for reference."""
    with open("/home/user/title-tag-optimizer/crawl_data.json", "w") as f:
        json.dump(results, f, indent=2)
    print(f"Saved raw crawl data for {len(results)} pages")


if __name__ == "__main__":
    results = crawl_all_urls()
    save_crawl_data(results)

    # Quick summary
    successes = sum(1 for r in results if isinstance(r["status"], int) and r["status"] == 200)
    errors = sum(1 for r in results if isinstance(r["status"], str) and r["status"].startswith("ERROR"))
    print(f"\nCrawl complete: {successes} OK, {errors} errors, {len(results)} total")
