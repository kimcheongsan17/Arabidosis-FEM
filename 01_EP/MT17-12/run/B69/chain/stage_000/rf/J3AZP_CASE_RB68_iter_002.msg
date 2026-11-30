1

   Abaqus 2023                                  Date 30-Nov-2026   Time 03:30:22
   For use by SEOUL NATIONAL UNIVERSITY under license from Dassault Systemes or its subsidiary.

                                                                                 
                                                                                 
 STEP    1     INCREMENT     1     STEP TIME    0.00    


                        S T E P       1     D Y N A M I C   A N A L Y S I S - I M P L I C I T  I N T E G R A T I O N


                                                                                          

          DYNAMIC APPLICATION PACKED SCHEME IS                 QUASI-STATIC        
          BACKWARD EULER (BWE) TIME INTEGRATOR IS USED

     AUTOMATIC TIME CONTROL WITH -
          A SUGGESTED INITIAL TIME INCREMENT OF                1.000E-03
          AND A TOTAL TIME PERIOD OF                            1.00    
          THE MINIMUM TIME INCREMENT ALLOWED IS                1.000E-08
          THE MAXIMUM TIME INCREMENT ALLOWED IS                 1.00    

          THE HALF-INCREMENT RESIDUALS WILL NOT BE CALCULATED

          INITIAL ACCELERATIONS WILL NOT BE CALCULATED
          AGGRESSIVE   TIME INCREMENTATION IS USED
          STEP AMPLITUDE IS                                    RAMP

 CONVERGENCE TOLERANCE PARAMETERS FOR FORCE    
     CRITERION FOR RESIDUAL FORCE     FOR A NONLINEAR PROBLEM          5.000E-03
     CRITERION FOR DISP.    CORRECTION IN A NONLINEAR PROBLEM          1.000E-02
 *** USER DEFINED VALUE OF AVERAGE FORCE     NORM                      0.250    
     ALTERNATE CRIT. FOR RESIDUAL FORCE     FOR A NONLINEAR PROBLEM    2.000E-02
     CRITERION FOR ZERO FORCE     RELATIVE TO TIME AVRG. FORCE         1.000E-05
     CRITERION FOR RESIDUAL FORCE     WHEN THERE IS ZERO FLUX          1.000E-05
     CRITERION FOR DISP.    CORRECTION WHEN THERE IS ZERO FLUX         1.000E-03
     CRITERION FOR RESIDUAL FORCE     FOR A LINEAR INCREMENT           1.000E-08
     FIELD CONVERSION RATIO                                             1.00    
     CRITERION FOR ZERO FORCE     REL. TO TIME AVRG. MAX. FORCE        1.000E-05
     CRITERION FOR ZERO DISP.    RELATIVE TO CHARACTERISTIC LENGTH     1.000E-08

 CONVERGENCE TOLERANCE PARAMETERS FOR MOMENT   
     CRITERION FOR RESIDUAL MOMENT    FOR A NONLINEAR PROBLEM          5.000E-03
     CRITERION FOR ROTATION CORRECTION IN A NONLINEAR PROBLEM          1.000E-02
 *** USER DEFINED VALUE OF AVERAGE MOMENT    NORM                      2.000E-02
     ALTERNATE CRIT. FOR RESIDUAL MOMENT    FOR A NONLINEAR PROBLEM    2.000E-02
     CRITERION FOR ZERO MOMENT    RELATIVE TO TIME AVRG. MOMENT        1.000E-05
     CRITERION FOR RESIDUAL MOMENT    WHEN THERE IS ZERO FLUX          1.000E-05
     CRITERION FOR ROTATION CORRECTION WHEN THERE IS ZERO FLUX         1.000E-03
     CRITERION FOR RESIDUAL MOMENT    FOR A LINEAR INCREMENT           1.000E-08
     FIELD CONVERSION RATIO                                             1.00    
     CRITERION FOR ZERO MOMENT    REL. TO TIME AVRG. MAX. MOMENT       1.000E-05

     VOLUMETRIC STRAIN COMPATIBILITY TOLERANCE FOR HYBRID SOLIDS       1.000E-05
     AXIAL STRAIN COMPATIBILITY TOLERANCE FOR HYBRID BEAMS             1.000E-05
     TRANS. SHEAR STRAIN COMPATIBILITY TOLERANCE FOR HYBRID BEAMS      1.000E-05
     SOFT CONTACT CONSTRAINT COMPATIBILITY TOLERANCE FOR P>P0          5.000E-03
     SOFT CONTACT CONSTRAINT COMPATIBILITY TOLERANCE FOR P=0.0         0.100    
     CONTACT FORCE ERROR TOLERANCE FOR CONVERT SDI=YES                 1.00    
     DISPLACEMENT COMPATIBILITY TOLERANCE FOR DCOUP ELEMENTS           1.000E-05
     ROTATION COMPATIBILITY TOLERANCE FOR DCOUP ELEMENTS               1.000E-05

 *** INDICATES USE OF NON-DEFAULT CONVERGENCE TOLERANCE PARAMETER
     SELECTED WITH *CONTROLS

 EQUILIBRIUM WILL BE CHECKED FOR SEVERE DISCONTINUITY ITERATIONS

 TIME INCREMENTATION CONTROL PARAMETERS:
     FIRST EQUILIBRIUM ITERATION FOR CONSECUTIVE DIVERGENCE CHECK              4
     EQUILIBRIUM ITERATION AT WHICH LOG. CONVERGENCE RATE CHECK BEGINS         8
     EQUILIBRIUM ITERATION AFTER WHICH ALTERNATE RESIDUAL IS USED              9
     MAXIMUM EQUILIBRIUM ITERATIONS ALLOWED                                   16
     EQUILIBRIUM ITERATION COUNT FOR CUT-BACK IN NEXT INCREMENT               10
     MAXIMUM EQUILIB. ITERS IN TWO INCREMENTS FOR TIME INCREMENT INCREASE      4
     MAXIMUM ITERATIONS FOR SEVERE DISCONTINUITIES                            50
     MAXIMUM ATTEMPTS ALLOWED IN AN INCREMENT                                  5
     MAXIMUM DISCON. ITERS IN TWO INCREMENTS FOR TIME INCREMENT INCREASE      50
     MAXIMUM CONTACT AUGMENTATIONS FOR *SURFACE BEHAVIOR,AUGMENTED LAGRANGE   50
     CUT-BACK FACTOR AFTER DIVERGENCE                                 0.2500    
     CUT-BACK FACTOR FOR TOO SLOW CONVERGENCE                         0.5000    
     CUT-BACK FACTOR AFTER TOO MANY EQUILIBRIUM ITERATIONS            0.7500    
     CUT-BACK FACTOR AFTER TOO MANY SEVERE DISCONTINUITY ITERATIONS   0.2500    
     CUT-BACK FACTOR AFTER PROBLEMS IN ELEMENT ASSEMBLY               0.2500    
     INCREASE FACTOR AFTER TWO INCREMENTS THAT CONVERGE QUICKLY        1.500    
     MAX. TIME INCREMENT INCREASE FACTOR ALLOWED                       1.500    
     MAX. TIME INCREMENT INCREASE FACTOR ALLOWED (DYNAMICS)            1.250    
     MAX. TIME INCREMENT INCREASE FACTOR ALLOWED (DIFFUSION)           2.000    
     MINIMUM TIME INCREMENT RATIO FOR EXTRAPOLATION TO OCCUR          0.1000    
     MAX. RATIO OF TIME INCREMENT TO STABILITY LIMIT                   1.000    
     FRACTION OF STABILITY LIMIT FOR NEW TIME INCREMENT               0.9500    
     TIME INCREMENT INCREASE FACTOR BEFORE A TIME POINT                1.000    
     GLOBAL STABILIZATION CONTROL IS NOT USED

          PRINT OF INCREMENT NUMBER, TIME, ETC., EVERY    1  INCREMENTS

 LINE SEARCH TOLERANCE PARAMETERS:
 *** MAXIMUM NUMBER OF ZERO-FINDING ITERATIONS                                 5
     MAXIMUM CORRECTION SCALE FACTOR                                    1.00    
     MINIMUM CORRECTION SCALE FACTOR                                   1.000E-04
     RESIDUAL REDUCTION FACTOR TO END LINE SEARCHING                   0.250    
     RATIO OF NEW TO OLD SCALE FACTORS TO END LINE SEARCHING           0.100    

 *** INDICATES USE OF NON-DEFAULT LINE SEARCH TOLERANCE PARAMETER
     SELECTED WITH *CONTROLS

     THE MAXIMUM NUMBER OF INCREMENTS IN THIS STEP IS                    1000

          LARGE DISPLACEMENT THEORY WILL BE USED

          UNSYMMETRIC MATRIX STORAGE AND SOLUTION WILL BE USED

     LINEAR EXTRAPOLATION WILL BE USED

     CHARACTERISTIC ELEMENT LENGTH      6.36    

     DETAILS REGARDING ACTUAL SOLUTION WAVEFRONT REQUESTED

     DETAILED OUTPUT OF DIAGNOSTICS TO DATABASE REQUESTED

     PRINT OF INCREMENT NUMBER, TIME, ETC., TO THE MESSAGE FILE EVERY     1  INCREMENTS

     ELEMENT OPERATIONS WILL BE CARRIED OUT IN PARALLEL USING   2 THREADS ON 1 DOMAIN

     PARALLEL CONTACT TRACKING ENABLED


     COLLECTING MODEL CONSTRAINT INFORMATION FOR OVERCONSTRAINT CHECKS

     COLLECTING STEP CONSTRAINT INFORMATION FOR OVERCONSTRAINT CHECKS


  INCREMENT     1 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.000E-03
 
     INITIAL ELEMENT LOAD BALANCE
            DOMAIN    1     THREAD    NUMBER OF ELEMENTS
                              1            432
                              2            684

 ***WARNING: THERE ARE 2 UNCONNECTED REGIONS IN THE MODEL.

 ***NOTE: SFM TYPE SURFACE ELEMENTS USED TO DEFINE CONTACT SURFACES NOT PART OF 
          A RIGID BODY MAY INCREASE THE NUMBER OR UNCONNECTED REGIONS REPORTED.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.142e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       26.8       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.419E+04   AT NODE        139   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         1.419E-02   AT NODE        139   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        1.419E-02   AT NODE        139   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                     1.420E+04   USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -8.358E-04   AT NODE        190   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -3.245E-03   AT NODE        197   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.245E-03   AT NODE        197   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.250e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      2.295E-02   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.237       AT NODE        214   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         3.502E-03   AT NODE        190   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.419E-02   AT NODE        139   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                     0.501       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -4.358E-04   AT NODE        190   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      7.125E-04   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     3.245E-03   AT NODE        197   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                      2.574E-02   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.908E-04   AT NODE        170   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         4.151E-03   AT NODE        190   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        3.087E-03   AT NODE        175   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -2.484E-06
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                     0.490       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.644E-06   AT NODE        497   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.894E-04   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     3.371E-04   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION   -2.818E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.000E-03,  FRACTION OF STEP COMPLETED  1.000E-03
 STEP TIME COMPLETED       1.000E-03,  TOTAL TIME COMPLETED        1.000E-03


  INCREMENT     2 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.000E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.131       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -9.427E-07   AT NODE        125   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         4.141E-03   AT NODE        190   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -9.788E-06   AT NODE        191   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      2.40       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.110E-08   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.860E-04   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.454E-06   AT NODE        884   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    1.500E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.000E-03,  FRACTION OF STEP COMPLETED  2.000E-03
 STEP TIME COMPLETED       2.000E-03,  TOTAL TIME COMPLETED        2.000E-03


  INCREMENT     3 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.500E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.230       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -2.582E-06   AT NODE        125   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         6.195E-03   AT NODE        190   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.722E-05   AT NODE        191   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      4.14       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            9.651E-08   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      5.727E-04   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -6.364E-06   AT NODE        884   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    1.832E-09
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    2.250E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.500E-03,  FRACTION OF STEP COMPLETED  3.500E-03
 STEP TIME COMPLETED       3.500E-03,  TOTAL TIME COMPLETED        3.500E-03


  INCREMENT     4 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  2.250E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.377       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -8.343E-06   AT NODE        125   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         9.256E-03   AT NODE        190   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -3.778E-05   AT NODE        191   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      6.72       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.382E-07   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      8.453E-04   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.374E-05   AT NODE        884   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    6.227E-09
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    3.375E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  2.250E-03,  FRACTION OF STEP COMPLETED  5.750E-03
 STEP TIME COMPLETED       5.750E-03,  TOTAL TIME COMPLETED        5.750E-03


  INCREMENT     5 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  3.375E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.597       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -2.640E-05   AT NODE        125   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         1.380E-02   AT NODE        190   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -8.099E-05   AT NODE        122   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      10.6       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.168E-06   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      1.239E-03   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.948E-05   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    2.079E-08
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    5.063E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  3.375E-03,  FRACTION OF STEP COMPLETED  9.125E-03
 STEP TIME COMPLETED       9.125E-03,  TOTAL TIME COMPLETED        9.125E-03


  INCREMENT     6 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  5.063E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.928       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -8.113E-05   AT NODE        125   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         2.054E-02   AT NODE        190   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.718E-04   AT NODE        122   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      16.3       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.967E-06   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      1.796E-03   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -6.204E-05   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    6.738E-08
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    7.594E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  5.063E-03,  FRACTION OF STEP COMPLETED  1.419E-02
 STEP TIME COMPLETED       1.419E-02,  TOTAL TIME COMPLETED        1.419E-02


  INCREMENT     7 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  7.594E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =  0.10000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       1.42       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -2.392E-04   AT NODE        125   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         3.046E-02   AT NODE        662   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -3.556E-04   AT NODE        682   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION    7.359E-07
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      24.8       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.328E-05   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.567E-03   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.270E-04   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    2.112E-07
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    1.139E-02

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  7.594E-03,  FRACTION OF STEP COMPLETED  2.178E-02
 STEP TIME COMPLETED       2.178E-02,  TOTAL TIME COMPLETED        2.178E-02


  INCREMENT     8 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.139E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            1

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       2.16       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -6.660E-04   AT NODE        125   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         4.521E-02   AT NODE        662   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        7.518E-04   AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -1.975E-06
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      37.3       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            4.377E-05   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      3.676E-03   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.504E-04   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    6.374E-07
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    1.709E-02

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.139E-02,  FRACTION OF STEP COMPLETED  3.317E-02
 STEP TIME COMPLETED       3.317E-02,  TOTAL TIME COMPLETED        3.317E-02


  INCREMENT     9 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.709E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       3.27       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.784E-03   AT NODE        122   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         6.690E-02   AT NODE        662   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        2.281E-03   AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      56.1       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.414E-04   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      5.552E-03   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -4.723E-04   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       3.27       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -4.236E-06   AT NODE        214   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         6.695E-02   AT NODE        662   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        4.970E-04   AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      56.0       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.152E-06   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      5.547E-03   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -5.050E-05   AT NODE        223   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    2.563E-02

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.709E-02,  FRACTION OF STEP COMPLETED  5.026E-02
 STEP TIME COMPLETED       5.026E-02,  TOTAL TIME COMPLETED        5.026E-02


  INCREMENT    10 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  2.563E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       4.92       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             5.365E-03   AT NODE        122   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         9.858E-02   AT NODE        662   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        7.558E-03   AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      84.1       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            4.554E-04   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      8.396E-03   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -9.426E-04   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       4.92       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.572E-05   AT NODE        214   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         9.871E-02   AT NODE        662   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        3.499E-03   AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -1.025E-05
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      84.1       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -4.709E-06   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      8.384E-03   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.707E-04   AT NODE        223   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    3.834E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    3.844E-02

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  2.563E-02,  FRACTION OF STEP COMPLETED  7.589E-02
 STEP TIME COMPLETED       7.589E-02,  TOTAL TIME COMPLETED        7.589E-02


  INCREMENT    11 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  3.844E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       7.37       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.373E-02   AT NODE        122   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.145       AT NODE        662   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        4.077E-02   AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      126.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.380E-03   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      1.269E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -4.183E-03   AT NODE        223   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       7.37       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -2.667E-03   AT NODE        784   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.155       AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        5.074E-02   AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      126.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.053E-05   AT NODE        784   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      1.266E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -5.669E-03   AT NODE        223   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION   -8.435E-05
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       7.37       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -4.462E-05   AT NODE        784   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.148       AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -6.671E-03   AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -1.116E-04
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      126.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            7.736E-07   AT NODE        784   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      1.266E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     7.237E-04   AT NODE        223   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    2.727E-05
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    5.767E-02

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  3.844E-02,  FRACTION OF STEP COMPLETED  0.114    
 STEP TIME COMPLETED       0.114    ,  TOTAL TIME COMPLETED        0.114    


  INCREMENT    12 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  5.767E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       11.0       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             3.408E-02   AT NODE        122   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.292       AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        6.990E-02   AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      189.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.979E-03   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.127E-02   AT NODE        223   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -7.143E-03   AT NODE        223   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       11.0       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.652E-04   AT NODE        171   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.291       AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        1.562E-03   AT NODE        784   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      189.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -5.253E-05   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.055E-02   AT NODE        223   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     7.206E-04   AT NODE        223   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION   -9.512E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    8.650E-02

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  5.767E-02,  FRACTION OF STEP COMPLETED  0.172    
 STEP TIME COMPLETED       0.172    ,  TOTAL TIME COMPLETED        0.172    


  INCREMENT    13 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  8.650E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       16.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             7.958E-02   AT NODE        122   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.316       AT NODE        881   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -0.128       AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      284.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.066E-02   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.892E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.123E-02   AT NODE        223   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =  0.10000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       16.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             5.674E-04   AT NODE        171   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.315       AT NODE        881   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.229E-02   AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -8.765E-05
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      283.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.487E-04   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.886E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     8.710E-04   AT NODE        784   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       16.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -4.125E-06   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.315       AT NODE        881   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -5.279E-04   AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      283.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            6.506E-07   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      2.886E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     8.177E-05   AT NODE        223   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    0.130    

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  8.650E-02,  FRACTION OF STEP COMPLETED  0.258    
 STEP TIME COMPLETED       0.258    ,  TOTAL TIME COMPLETED        0.258    


  INCREMENT    14 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.130    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       24.5       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.186       AT NODE        190   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.470       AT NODE        881   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -8.476E-02   AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      422.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.608E-02   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      4.370E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.036E-02   AT NODE        223   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            1

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       24.5       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             2.720E-03   AT NODE        190   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.470       AT NODE        881   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -3.219E-03   AT NODE        376   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      422.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -3.709E-04   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      4.360E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     9.888E-04   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       24.5       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -3.388E-05   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.470       AT NODE        881   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -3.040E-05   AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      422.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.432E-06   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      4.360E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     4.871E-06   AT NODE        223   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    0.195    

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.130    ,  FRACTION OF STEP COMPLETED  0.388    
 STEP TIME COMPLETED       0.388    ,  TOTAL TIME COMPLETED        0.388    


  INCREMENT    15 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.195    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       36.5       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.462       AT NODE        190   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.718       AT NODE        826   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -8.659E-02   AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      626.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            6.286E-02   AT NODE        773   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      6.620E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.079E-02   AT NODE        223   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       36.5       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.148E-02   AT NODE        190   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.716       AT NODE        826   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        4.521E-03   AT NODE        224   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      626.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            8.612E-04   AT NODE        681   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      6.603E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.620E-03   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       36.5       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -2.668E-04   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.716       AT NODE        826   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        1.655E-05   AT NODE        224   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      626.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.571E-05   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      6.603E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.570E-06   AT NODE        223   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    0.292    

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.195    ,  FRACTION OF STEP COMPLETED  0.583    
 STEP TIME COMPLETED       0.583    ,  TOTAL TIME COMPLETED        0.583    


  INCREMENT    16 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.292    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       54.5       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.952       AT NODE        190   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.15       AT NODE        826   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -0.122       AT NODE        223   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      942.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -0.179       AT NODE        913   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      0.101       AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.217E-02   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       54.6       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -5.454E-02   AT NODE        214   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.14       AT NODE        826   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -7.492E-03   AT NODE        634   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      939.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -2.077E-03   AT NODE        924   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      0.101       AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.567E-03   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       54.6       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -2.151E-03   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.14       AT NODE        826   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -4.291E-05   AT NODE        784   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      939.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            6.294E-05   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      0.101       AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.416E-05   AT NODE        223   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     4


 AVERAGE FORCE                       54.6       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.526E-04   AT NODE        214   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.          1.14       AT NODE        826   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        6.461E-07   AT NODE        732   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      939.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -4.652E-07   AT NODE        925   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      0.101       AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -6.198E-08   AT NODE        216   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED

 ITERATION SUMMARY FOR THE INCREMENT:   4 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  4 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.292    ,  FRACTION OF STEP COMPLETED  0.875    
 STEP TIME COMPLETED       0.875    ,  TOTAL TIME COMPLETED        0.875    


  INCREMENT    17 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.125    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       62.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -0.345       AT NODE        214   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.518       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        2.898E-02   AT NODE        913   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                     1.096E+03   USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -7.887E-02   AT NODE        913   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      4.423E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.492E-03   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       62.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -3.261E-02   AT NODE        214   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.517       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        6.474E-04   AT NODE        190   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                     1.096E+03   USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -4.158E-04   AT NODE        913   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      4.420E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.143E-04   AT NODE        903   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     2773
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.241e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       62.4       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -7.660E-04   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.517       AT NODE        821   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        4.718E-06   AT NODE        913   DOF  2
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                     1.096E+03   USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -2.352E-05   AT NODE        913   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION      4.420E-02   AT NODE        180   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     8.847E-07   AT NODE        900   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.125    ,  FRACTION OF STEP COMPLETED   1.00    
 STEP TIME COMPLETED        1.00    ,  TOTAL TIME COMPLETED         1.00    

     RESTART INFORMATION WRITTEN IN STEP   1  AFTER INCREMENT    17


          THE ANALYSIS HAS BEEN COMPLETED



     ANALYSIS SUMMARY:
     TOTAL OF         17  INCREMENTS
                       0  CUTBACKS IN AUTOMATIC INCREMENTATION
                      35  ITERATIONS INCLUDING CONTACT ITERATIONS IF PRESENT
                      35  PASSES THROUGH THE EQUATION SOLVER OF WHICH 
                      35  INVOLVE MATRIX DECOMPOSITION, INCLUDING
                       0  DECOMPOSITION(S) OF THE MASS MATRIX
                       1  REORDERING OF EQUATIONS TO MINIMIZE WAVEFRONT
                       0  ADDITIONAL RESIDUAL EVALUATIONS FOR LINE SEARCHES
                       0  ADDITIONAL OPERATOR EVALUATIONS FOR LINE SEARCHES
                       6  WARNING MESSAGES DURING USER INPUT PROCESSING
                       1  WARNING MESSAGES DURING ANALYSIS
                       0  ANALYSIS WARNINGS ARE NUMERICAL PROBLEM MESSAGES
                       0  ANALYSIS WARNINGS ARE NEGATIVE EIGENVALUE MESSAGES
                       0  ERROR MESSAGES



     JOB TIME SUMMARY
       USER TIME (SEC)      =      6.3    
       SYSTEM TIME (SEC)    =     0.80    
       TOTAL CPU TIME (SEC) =      7.1    
       WALLCLOCK TIME (SEC) =            5
       MEMORY PEAK (GB)     =            0
