# Abaqus/CAE: open a new membrane ODB, then File > Run Script.
from abaqus import session
from abaqusConstants import CONTOURS_ON_DEF, INTEGRATION_POINT, OFF, UNIFORM, PNG, COLOR
import os
import sys
import visualization


def show(viewport):
    odb = viewport.displayedObject
    if odb is None or not hasattr(odb, 'steps'):
        raise RuntimeError('Open a MEMBRANE_NPM ODB first')
    step = list(odb.steps.values())[-1]
    if 'N11_ACC_APPROX' not in step.frames[-1].fieldOutputs:
        raise RuntimeError('This is not a membrane N/m ODB')
    viewport.odbDisplay.setFrame(step=len(odb.steps)-1, frame=len(step.frames)-1)
    viewport.odbDisplay.setDeformedVariable(variableLabel='U')
    viewport.odbDisplay.setPrimaryVariable(variableLabel='N11_ACC_APPROX', outputPosition=INTEGRATION_POINT)
    viewport.odbDisplay.basicOptions.setValues(noResultsColor='#A0A0A0', averageElementOutput=OFF)
    viewport.odbDisplay.commonOptions.setValues(deformationScaling=UNIFORM, uniformScaleFactor=1.0)
    viewport.odbDisplay.display.setValues(plotState=(CONTOURS_ON_DEF,))
    viewport.view.setValues(session.views['Front'])
    viewport.view.fitView()
    print('Approx accumulated membrane force per width [N/m]; PEDI1+AZ outer; others gray.')


viewport = session.viewports[session.currentViewportName]
if '--preview' in sys.argv:
    root = os.getcwd()
    if not os.path.isfile(os.path.join(root, 'MEMBRANE_NPM_AUDIT.json')):
        raise RuntimeError('Run --preview from the new membrane folder')
    session.printOptions.setValues(rendition=COLOR, vpDecorations=OFF)
    session.pngOptions.setValues(imageSize=(1600, 1000))
    for case in ('MT17-12', 'MT17-3', 'WT17-3', 'WT17-12'):
        odb = session.openOdb(name=os.path.join(root, case, case+'_FINAL_CUMULATIVE_MEMBRANE_NPM.odb'), readOnly=True)
        viewport.setValues(displayedObject=odb)
        show(viewport)
        session.printToFile(fileName=os.path.join(root, case, 'MEMBRANE_NPM_PREVIEW'), format=PNG,
                            canvasObjects=(viewport,))
        odb.close()
else:
    show(viewport)
